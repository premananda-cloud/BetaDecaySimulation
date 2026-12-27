"""Web interface over the orchestrator. It holds no simulation logic of its own."""
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import (FileResponse, JSONResponse, PlainTextResponse, RedirectResponse,
                               Response)
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.trustedhost import TrustedHostMiddleware

from orchestrator import study
from orchestrator.runner import Runner, fingerprint
from orchestrator.settings import RunSettings
from orchestrator.store import FINISHED, Store

from . import charts, forms, results
from .worker import Worker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODE_NAMES = {"0nubb": "0νββ", "2nubb": "2νββ"}
STATES = ("queued", "running", *FINISHED)
LOG_TAIL_BYTES = 4000
LOG_TAIL_LINES = 12


def local_time(text):
    return datetime.fromisoformat(text).astimezone().strftime("%d %b %Y, %H:%M")


def percent(run):
    return 100 * run.progress // run.settings.events


def create_app(runs_dir, simulator):
    store = Store(runs_dir)
    runner = Runner(store, Path(simulator).resolve())
    worker = Worker(runner)

    templates = Jinja2Templates(directory=HERE / "templates")
    templates.env.globals.update(mode_names=MODE_NAMES, states=STATES)
    templates.env.globals.update(in_window=results.list_cell,
                                 default_fwhm=results.DEFAULT_FWHM,
                                 default_half_window=results.DEFAULT_HALF_WINDOW)
    templates.env.filters.update(local_time=local_time, percent=percent,
                                 thousands=lambda n: f"{n:,}".replace(",", "\u202f"))

    @asynccontextmanager
    async def lifespan(app):
        runner.recover()
        yield
        worker.stop()

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    # Stops other websites from reaching this server through a name that resolves to us.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    @app.middleware("http")
    async def same_origin_posts(request: Request, call_next):
        # Another website open in the browser must not be able to start or delete runs.
        origin = request.headers.get("origin")
        if request.method == "POST" and origin and urlsplit(origin).netloc != request.headers.get("host"):
            return PlainTextResponse("request from another site refused", status_code=403)
        return await call_next(request)

    def page(request, template, status_code=200, **context):
        return templates.TemplateResponse(request, template, context, status_code=status_code)

    def redirect(url):
        return RedirectResponse(url, status_code=303)

    def find(run_id):
        try:
            return store.get(run_id)
        except KeyError:
            raise HTTPException(404, f"There is no run {run_id}.")

    @app.exception_handler(StarletteHTTPException)
    async def refused(request, error):
        # People get a page; scripts fetching data get JSON.
        if "text/html" not in request.headers.get("accept", "") and error.status_code != 404:
            return JSONResponse({"detail": error.detail}, status_code=error.status_code)
        title = "Not found" if error.status_code == 404 else "Not possible"
        return page(request, "message.html", error.status_code, title=title, text=error.detail)

    @app.exception_handler(Exception)
    async def broke(request, error):
        logging.error("request failed", exc_info=error)
        return page(request, "message.html", 500, title="Something went wrong",
                    text="Your runs are safe. Go back and try again. If it repeats, restart the "
                         "presenter and keep what the terminal printed.")

    @app.get("/help")
    def help_page(request: Request):
        return page(request, "help.html")

    @app.get("/")
    def home():
        return redirect("/runs")

    def run_list(name, mode, state):
        runs = store.list()
        everything = len(runs)
        active = any(r.status in ("queued", "running") for r in runs)
        running = any(r.status == "running" for r in runs)
        waiting = any(r.status == "queued" for r in runs) and not running
        runs = [r for r in reversed(runs)
                if name.lower() in r.name.lower()
                and mode in ("", r.settings.mode) and state in ("", r.status)]
        return dict(runs=runs, total=everything, active=active, waiting=waiting,
                    name=name, mode=mode, state=state)

    @app.get("/runs")
    def runs(request: Request, name: str = "", mode: str = "", state: str = ""):
        return page(request, "runs.html", **run_list(name, mode, state))

    @app.get("/runs/table")
    def table(request: Request, name: str = "", mode: str = "", state: str = ""):
        return page(request, "_table.html", **run_list(name, mode, state))

    @app.post("/queue/start")
    def start_queue():
        worker.start()
        return redirect("/runs")

    @app.get("/runs/new")
    def new_run(request: Request, source: int | None = None):
        values = forms.from_run(find(source)) if source is not None else forms.defaults()
        return page(request, "new_run.html", nav="/runs/new", values=values, errors={})

    @app.post("/runs")
    def create(request: Request, name: str = Form(""), mode: str = Form(""),
               radius: str = Form(""), height: str = Form(""), events: str = Form(""),
               seed: str = Form(""), tail: str = Form(""), action: str = Form("start")):
        values = dict(name=name.strip(), mode=mode, radius=radius, height=height,
                      events=events, seed=seed, tail=tail)
        settings, errors = forms.parse(values)
        if errors:
            return page(request, "new_run.html", 422, nav="/runs/new", values=values,
                        errors=errors)
        run = store.add(settings, values["name"])
        if action == "start":
            worker.start()
        return redirect(f"/runs/{run.id}")

    def log_tail(run):
        if not run.log_file.is_file():
            return ""
        with open(run.log_file, "rb") as log:
            log.seek(max(0, run.log_file.stat().st_size - LOG_TAIL_BYTES))
            lines = log.read().decode(errors="replace").splitlines()
        return "\n".join(lines[-LOG_TAIL_LINES:])

    @app.get("/runs/{run_id}")
    def detail(request: Request, run_id: int):
        run = find(run_id)
        return page(request, "run_detail.html", run=run, log=log_tail(run))

    @app.get("/runs/{run_id}/status")
    def status(request: Request, run_id: int):
        run = find(run_id)
        if run.status in FINISHED:  # reload the whole page once, with the final log
            return Response(status_code=204, headers={"HX-Refresh": "true"})
        return page(request, "_status.html", run=run)

    def finished(run_id):
        run = find(run_id)
        if run.status != "done" or not run.data_file.is_file():
            raise HTTPException(409, "This run has no result.")
        return run

    def analyse(function, run, fwhm, half_window, view):
        if view not in ("full", "near"):
            raise HTTPException(422, "view must be full or near")
        try:
            return function(run, fwhm, half_window, view)
        except ValueError as error:  # bad value, or a tail cut too close to the window
            raise HTTPException(422, str(error))

    @app.get("/runs/{run_id}/results")
    def result_data(run_id: int, fwhm: float = results.DEFAULT_FWHM,
                    window: float = results.DEFAULT_HALF_WINDOW, view: str = "full"):
        return analyse(results.payload, finished(run_id), fwhm, window, view)

    @app.get("/runs/{run_id}/spectrum.csv")
    def spectrum_file(run_id: int, fwhm: float = results.DEFAULT_FWHM,
                      window: float = results.DEFAULT_HALF_WINDOW, view: str = "full"):
        text = analyse(results.spectrum_csv, finished(run_id), fwhm, window, view)
        return PlainTextResponse(text, media_type="text/csv", headers={
            "Content-Disposition": f'attachment; filename="run{run_id}-spectrum.csv"'})

    @app.get("/runs/{run_id}/events.root")
    def events_file(run_id: int):
        return FileResponse(finished(run_id).data_file, filename=f"run{run_id}-events.root")

    @app.get("/runs/{run_id}/log")
    def log(run_id: int):
        run = find(run_id)
        if not run.log_file.is_file():
            raise HTTPException(404, "This run has no log yet.")
        return FileResponse(run.log_file, media_type="text/plain; charset=utf-8")

    @app.post("/runs/{run_id}/cancel")
    def cancel(run_id: int):
        find(run_id)
        try:
            store.request_cancel(run_id)
        except ValueError:
            pass  # it finished while the page was open
        return redirect(f"/runs/{run_id}")

    @app.get("/delete")
    def confirm_delete(request: Request):
        ids = [int(i) for i in request.query_params.getlist("id") if i.isdigit()]
        if not ids:
            return page(request, "message.html", title="Nothing selected",
                        text="Select one or more runs first.")
        return page(request, "confirm_delete.html", runs=[find(i) for i in ids])

    @app.post("/delete")
    def delete(request: Request, id: list[int] = Form(...)):
        refused = []
        for run_id in id:
            find(run_id)
            try:
                store.delete(run_id)
            except ValueError:
                refused.append(str(run_id))
        if refused:
            return page(request, "message.html", 409, title="Still running",
                        text=f"Run {', '.join(refused)} is running. Cancel it before deleting.")
        return redirect("/runs")

    @app.get("/compare")
    def compare(request: Request, fwhm: float = results.DEFAULT_FWHM,
                window: float = results.DEFAULT_HALF_WINDOW, view: str = "full"):
        ids = sorted({int(i) for i in request.query_params.getlist("id") if i.isdigit()})
        context = dict(runs=[], fwhm=fwhm, window=window, view=view, error="", result=None)
        if not 2 <= len(ids) <= charts.MAX_COMPARED:
            context["error"] = f"Tick 2 to {charts.MAX_COMPARED} finished runs in the list, then choose Compare."
            return page(request, "compare.html", **context)
        context["runs"] = [finished(i) for i in ids]
        try:
            if view not in ("full", "near"):
                raise ValueError("view must be full or near")
            context["result"] = charts.comparison(context["runs"], fwhm, window, view, MODE_NAMES)
        except ValueError as error:
            context["error"] = str(error)
        return page(request, "compare.html", 422 if context["error"] else 200, **context)

    def study_form():
        s = RunSettings()
        return {"parameter": "size", "values": "0.5, 1, 2, 4", "metric": "containment",
                "mode": "0nubb", "events": str(s.events), "seed": str(s.seed),
                "radius": f"{s.radius_cm:g}", "height": f"{s.height_cm:g}", "window": ""}

    def read_study(form):
        """Returns (base settings, values, half window or None), or raises ValueError."""
        if form["parameter"] not in study.PARAMETERS:
            raise ValueError("Unknown setting to vary.")
        if form["metric"] not in ("containment", "window"):
            raise ValueError("Unknown result to show.")
        if form["parameter"] == "resolution" and form["metric"] == "containment":
            raise ValueError("Containment does not depend on resolution. Show the window fraction instead.")
        values = study.parse_values(form["values"])
        settings, errors = forms.parse({"name": "", "mode": form["mode"], "radius": form["radius"],
                                        "height": form["height"], "events": form["events"],
                                        "seed": form["seed"], "tail": ""})
        if errors:
            raise ValueError(" ".join(errors.values()))
        try:
            half = float(form["window"]) if form["window"].strip() else None
        except ValueError:
            raise ValueError("Window must be a number, or empty.")
        if half is not None:
            results.settings(results.DEFAULT_FWHM, half)
        elif form["parameter"] != "resolution":
            half = results.DEFAULT_HALF_WINDOW
        for value in values:  # every point must be possible
            if form["parameter"] == "resolution":
                results.settings(value, half if half is not None else value / 2)
            else:
                study.settings_for(settings, form["parameter"], value)
        return settings, values, half

    def study_page(request, form, rows=None, error="", status_code=200):
        pending = any(r["run"] and r["run"].status in ("queued", "running") for r in rows or [])
        label = "contained in the crystal" if form["metric"] == "containment" else "in the window"
        plot = None
        if rows:
            points = [{k: r[k] for k in ("value", "y", "error", "limit")}
                      for r in rows if r["y"] is not None]
            plot = {"kind": "study", "points": points, "mode": form["mode"],
                    "x": study.PARAMETERS[form["parameter"]], "y": f"decays {label} (%)"}
        query = urlencode(form)
        return page(request, "study.html", status_code, nav="/study", form=form, rows=rows,
                    error=error, pending=pending, plot=plot, label=label, query=query,
                    parameters=study.PARAMETERS)

    def study_rows(form):
        base, values, half = read_study(form)
        return charts.study(store.list(), fingerprint(runner.simulator), base,
                            form["parameter"], values, form["metric"], half)

    @app.get("/study")
    def show_study(request: Request):
        form = study_form()
        if "parameter" not in request.query_params:
            return study_page(request, form)
        form.update({k: v for k, v in request.query_params.items() if k in form})
        try:
            return study_page(request, form, study_rows(form))
        except ValueError as error:
            return study_page(request, form, error=str(error), status_code=422)

    @app.post("/study")
    async def start_study(request: Request):
        sent = await request.form()
        form = {k: str(sent.get(k, v)) for k, v in study_form().items()}
        try:
            base, values, _ = read_study(form)
            if not runner.simulator.is_file():
                raise ValueError("The simulator is not built. Run scripts/build.sh.")
            study.queue_missing(store, base, form["parameter"], values, fingerprint(runner.simulator))
        except ValueError as error:
            return study_page(request, form, error=str(error), status_code=422)
        if store.list("queued"):
            worker.start()
        return redirect(f"/study?{urlencode(form)}")

    @app.get("/study.csv")
    def study_file(request: Request):
        form = study_form() | {k: v for k, v in request.query_params.items() if k in study_form()}
        try:
            rows = study_rows(form)
        except ValueError as error:
            raise HTTPException(422, str(error))
        lines = [f"# study of {form['parameter']}, {form['metric']} in percent, {form['mode']}, "
                 f"{form['events']} events, seed {form['seed']}",
                 "value,percent,statistical_error,upper_limit,run"]
        for r in rows:
            number = ["" if r[k] is None else f"{r[k]:.6g}" for k in ("y", "error")]
            lines.append(f"{r['value']:g},{number[0]},{number[1]},{int(r['limit'])},"
                         f"{r['run'].id if r['run'] else ''}")
        return PlainTextResponse("\n".join(lines) + "\n", media_type="text/csv", headers={
            "Content-Disposition": 'attachment; filename="study.csv"'})

    return app

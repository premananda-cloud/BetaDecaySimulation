"""What a run is made of. Every value is checked before it reaches a macro."""
from dataclasses import asdict, dataclass

MODES = ("0nubb", "2nubb")


@dataclass(frozen=True)
class RunSettings:
    mode: str = "2nubb"
    events: int = 10000
    radius_cm: float = 4.0
    height_cm: float = 8.0
    seed: int = 12345
    threads: int = 0          # 0 lets Geant4 decide
    esum_min_kev: float = 0.0  # 2nubb only: generate the endpoint tail

    def __post_init__(self):
        if self.mode not in MODES:
            raise ValueError(f"mode must be one of {', '.join(MODES)}")
        for name, kinds, low, high in (
            ("events", int, 1, 10_000_000),
            ("radius_cm", (int, float), 0.1, 20),
            ("height_cm", (int, float), 0.1, 40),
            ("seed", int, 1, 900_000_000),
            ("threads", int, 0, 64),
            ("esum_min_kev", (int, float), 0, 2035),
        ):
            value = getattr(self, name)
            # The type check keeps free text out of the macro.
            if isinstance(value, bool) or not isinstance(value, kinds) or not low <= value <= high:
                raise ValueError(f"{name} must be between {low} and {high}, got {value!r}")
        if self.esum_min_kev and self.mode != "2nubb":
            raise ValueError("esum_min_kev applies to 2nubb only")

    @property
    def progress_interval(self):
        return max(1, self.events // 100)

    def macro(self):
        lines = [f"/run/numberOfThreads {self.threads}"] if self.threads else []
        lines += [
            f"/bb/detector/radius {self.radius_cm} cm",
            f"/bb/detector/height {self.height_cm} cm",
            "/run/initialize",
            f"/bb/mode {self.mode}",
            f"/bb/esumMin {self.esum_min_kev} keV",
            f"/random/setSeeds {self.seed} 67890",
            "/analysis/setFileName events.root",
            f"/run/printProgress {self.progress_interval}",
            f"/run/beamOn {self.events}",
        ]
        return "\n".join(lines) + "\n"

    def to_dict(self):
        return asdict(self)

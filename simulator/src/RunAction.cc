#include "RunAction.hh"
#include "GeneratorConfig.hh"

#include "G4AnalysisManager.hh"
#include "G4Run.hh"

RunAction::RunAction(const GeneratorConfig& config) : fConfig(config) {
    auto* analysis = G4AnalysisManager::Instance();
    analysis->SetDefaultFileType("root");
    analysis->SetNtupleMerging(true);  // one file, not one per thread

    // Column order must match EventAction.
    analysis->CreateNtuple("events", "Simulated decays");
    analysis->CreateNtupleIColumn("event_id");
    analysis->CreateNtupleSColumn("isotope");
    analysis->CreateNtupleSColumn("mode");
    analysis->CreateNtupleIColumn("n_electrons");
    analysis->CreateNtupleDColumn("sum_electron_keV");
    analysis->CreateNtupleDColumn("e1_keV");
    analysis->CreateNtupleDColumn("e2_keV");
    analysis->CreateNtupleDColumn("edep_keV");
    analysis->CreateNtupleDColumn("x_mm");
    analysis->CreateNtupleDColumn("y_mm");
    analysis->CreateNtupleDColumn("z_mm");
    analysis->CreateNtupleDColumn("esum_min_keV");
    analysis->CreateNtupleDColumn("to_all_events");
    analysis->FinishNtuple();
}

void RunAction::BeginOfRunAction(const G4Run*) {
    auto* analysis = G4AnalysisManager::Instance();
    if (analysis->GetFileName().empty()) analysis->SetFileName("bb_events.root");
    analysis->OpenFile();
}

void RunAction::EndOfRunAction(const G4Run* run) {
    auto* analysis = G4AnalysisManager::Instance();
    analysis->Write();
    analysis->CloseFile(false);  // keep the file name for the next run

    if (IsMaster()) {
        G4cout << "Run " << run->GetRunID() << ": " << run->GetNumberOfEvent() << " "
               << fConfig.isotope << " " << fConfig.mode << " decays written to "
               << analysis->GetFileName() << G4endl;
    }
}

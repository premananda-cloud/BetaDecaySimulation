// src/main.cc
#include "G4RunManagerFactory.hh"
#include "G4UImanager.hh"
#include "G4VisExecutive.hh"
#include "G4UIExecutive.hh"
#include "G4ScoringManager.hh"

#include "DetectorConstruction.hh"
#include "PhysicsList.hh"
#include "ActionInitialization.hh"
#include "BetaDecay.hh"

int main(int argc, char** argv) {
    // Detect interactive mode (if no arguments) and define UI session
    G4UIExecutive* ui = nullptr;
    if (argc == 1) {
        ui = new G4UIExecutive(argc, argv);
    }
    
    // Construct the run manager
    auto* runManager = G4RunManagerFactory::CreateRunManager();
    
    // Enable scoring manager (optional, for advanced scoring)
    G4ScoringManager::GetScoringManager();
    
    // Set mandatory initialization classes
    runManager->SetUserInitialization(new DetectorConstruction());
    runManager->SetUserInitialization(new PhysicsList());
    runManager->SetUserInitialization(new ActionInitialization());
    
    // Initialize G4 kernel
    runManager->Initialize();
    
    G4UImanager* UImanager = G4UImanager::GetUIpointer();
    G4int status = 0;

    if (!ui) {
        // Batch mode: no visualization, so no display is needed
        const G4String fileName = argv[1];
        status = UImanager->ApplyCommand("/control/execute " + fileName);
    } else {
        // Interactive mode
        G4VisManager* visManager = new G4VisExecutive();
        visManager->Initialize();
        UImanager->ApplyCommand("/control/execute init_vis.mac");
        ui->SessionStart();
        delete ui;
        delete visManager;
    }

    // Job termination
    delete runManager;

    return status == 0 ? 0 : 1;
}
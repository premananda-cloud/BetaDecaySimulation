#include "EventAction.hh"
#include "CrystalSD.hh"
#include "PrimaryGeneratorAction.hh"

#include "G4AnalysisManager.hh"
#include "G4Electron.hh"
#include "G4Event.hh"
#include "G4PrimaryParticle.hh"
#include "G4PrimaryVertex.hh"
#include "G4RunManager.hh"
#include "G4SDManager.hh"
#include "G4SystemOfUnits.hh"

#include <vector>

void EventAction::EndOfEventAction(const G4Event* event) {
    std::vector<G4double> energies;
    G4double sum = 0.0;
    for (G4int i = 0; i < event->GetNumberOfPrimaryVertex(); ++i) {
        const auto* particle = event->GetPrimaryVertex(i)->GetPrimary();
        if (particle->GetParticleDefinition() != G4Electron::Definition()) continue;
        energies.push_back(particle->GetKineticEnergy() / keV);
        sum += energies.back();
    }

    const auto* generator = static_cast<const PrimaryGeneratorAction*>(
        G4RunManager::GetRunManager()->GetUserPrimaryGeneratorAction());

    auto* analysis = G4AnalysisManager::Instance();
    analysis->FillNtupleIColumn(0, event->GetEventID());
    analysis->FillNtupleSColumn(1, generator->Isotope());
    analysis->FillNtupleSColumn(2, generator->Mode());
    analysis->FillNtupleIColumn(3, static_cast<G4int>(energies.size()));
    analysis->FillNtupleDColumn(4, sum);
    analysis->FillNtupleDColumn(5, energies.size() > 0 ? energies[0] : 0.0);
    analysis->FillNtupleDColumn(6, energies.size() > 1 ? energies[1] : 0.0);
    const auto* crystal = static_cast<const CrystalSD*>(
        G4SDManager::GetSDMpointer()->FindSensitiveDetector(CrystalSD::Name));
    analysis->FillNtupleDColumn(7, crystal->Energy() / keV);

    const G4ThreeVector position = event->GetNumberOfPrimaryVertex() > 0
        ? event->GetPrimaryVertex(0)->GetPosition() : G4ThreeVector();
    analysis->FillNtupleDColumn(8, position.x() / mm);
    analysis->FillNtupleDColumn(9, position.y() / mm);
    analysis->FillNtupleDColumn(10, position.z() / mm);

    analysis->FillNtupleDColumn(11, generator->EsumMin() / keV);
    analysis->FillNtupleDColumn(12, generator->ToAllEvents());

    analysis->AddNtupleRow();
}

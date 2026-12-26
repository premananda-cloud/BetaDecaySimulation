#include "CrystalSD.hh"

#include "G4Step.hh"

G4bool CrystalSD::ProcessHits(G4Step* step, G4TouchableHistory*) {
    fEnergy += step->GetTotalEnergyDeposit();
    return true;
}

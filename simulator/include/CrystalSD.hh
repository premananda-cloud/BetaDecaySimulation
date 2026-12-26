#ifndef CRYSTALSD_HH
#define CRYSTALSD_HH

#include "G4VSensitiveDetector.hh"

// Sums the energy deposited in the crystal during one event.
class CrystalSD : public G4VSensitiveDetector {
public:
    static constexpr const char* Name = "CrystalSD";

    explicit CrystalSD(const G4String& name) : G4VSensitiveDetector(name) {}

    void Initialize(G4HCofThisEvent*) override { fEnergy = 0.0; }
    G4bool ProcessHits(G4Step* step, G4TouchableHistory*) override;

    G4double Energy() const { return fEnergy; }

private:
    G4double fEnergy = 0.0;
};

#endif

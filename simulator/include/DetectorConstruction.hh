#ifndef DETECTORCONSTRUCTION_HH
#define DETECTORCONSTRUCTION_HH

#include "G4GenericMessenger.hh"
#include "G4SystemOfUnits.hh"
#include "G4ThreeVector.hh"
#include "G4VUserDetectorConstruction.hh"
#include <memory>

// A bare cylindrical germanium crystal in vacuum, centred on the origin with
// its axis along z. The crystal is also the decay source.
class DetectorConstruction : public G4VUserDetectorConstruction {
public:
    DetectorConstruction();

    G4VPhysicalVolume* Construct() override;
    void ConstructSDandField() override;

    // Uniform random point inside the crystal.
    G4ThreeVector SamplePoint() const;

private:
    G4double fRadius = 4.0 * cm;
    G4double fHeight = 8.0 * cm;
    std::unique_ptr<G4GenericMessenger> fMessenger;
};

#endif

#include "DetectorConstruction.hh"
#include "CrystalSD.hh"

#include "G4Box.hh"
#include "G4Element.hh"
#include "G4Isotope.hh"
#include "G4LogicalVolume.hh"
#include "G4Material.hh"
#include "G4NistManager.hh"
#include "G4PVPlacement.hh"
#include "G4PhysicalConstants.hh"
#include "G4SDManager.hh"
#include "G4Tubs.hh"
#include "Randomize.hh"

#include <algorithm>
#include <cmath>

namespace {

// Germanium enriched to 87 % Ge-76, the rest taken as Ge-74.
G4Material* EnrichedGermanium() {
    auto* ge74 = new G4Isotope("Ge74", 32, 74, 73.9212 * g / mole);
    auto* ge76 = new G4Isotope("Ge76", 32, 76, 75.9214 * g / mole);
    auto* element = new G4Element("EnrichedGe", "Ge", 2);
    element->AddIsotope(ge76, 87.0 * perCent);
    element->AddIsotope(ge74, 13.0 * perCent);

    // Natural density scaled by the heavier mean atomic mass.
    const G4double density = 5.323 * g / cm3 * element->GetA() / (72.63 * g / mole);
    auto* material = new G4Material("EnrichedGermanium", density, 1);
    material->AddElement(element, 1);
    return material;
}

}  // namespace

DetectorConstruction::DetectorConstruction() {
    fMessenger = std::make_unique<G4GenericMessenger>(this, "/bb/detector/", "Germanium crystal");

    // Geometry is fixed once /run/initialize has been called.
    auto& radiusCmd = fMessenger->DeclarePropertyWithUnit("radius", "cm", fRadius, "Crystal radius");
    radiusCmd.SetRange("value > 0");
    radiusCmd.SetStates(G4State_PreInit);
    radiusCmd.command->SetToBeBroadcasted(false);

    auto& heightCmd = fMessenger->DeclarePropertyWithUnit("height", "cm", fHeight, "Crystal height");
    heightCmd.SetRange("value > 0");
    heightCmd.SetStates(G4State_PreInit);
    heightCmd.command->SetToBeBroadcasted(false);
}

G4VPhysicalVolume* DetectorConstruction::Construct() {
    auto* vacuum = G4NistManager::Instance()->FindOrBuildMaterial("G4_Galactic");

    const G4double halfWorld = 2.0 * std::max(fRadius, 0.5 * fHeight);
    auto* worldSolid = new G4Box("World", halfWorld, halfWorld, halfWorld);
    auto* worldLogic = new G4LogicalVolume(worldSolid, vacuum, "World");
    auto* world = new G4PVPlacement(nullptr, G4ThreeVector(), worldLogic, "World",
                                    nullptr, false, 0, true);

    auto* crystalSolid = new G4Tubs("Crystal", 0.0, fRadius, 0.5 * fHeight, 0.0, twopi);
    auto* crystalLogic = new G4LogicalVolume(crystalSolid, EnrichedGermanium(), "Crystal");
    new G4PVPlacement(nullptr, G4ThreeVector(), crystalLogic, "Crystal",
                      worldLogic, false, 0, true);

    return world;
}

void DetectorConstruction::ConstructSDandField() {
    auto* detector = new CrystalSD(CrystalSD::Name);
    G4SDManager::GetSDMpointer()->AddNewDetector(detector);
    SetSensitiveDetector("Crystal", detector);
}

G4ThreeVector DetectorConstruction::SamplePoint() const {
    const G4double r = fRadius * std::sqrt(G4UniformRand());
    const G4double phi = twopi * G4UniformRand();
    const G4double z = fHeight * (G4UniformRand() - 0.5);
    return {r * std::cos(phi), r * std::sin(phi), z};
}

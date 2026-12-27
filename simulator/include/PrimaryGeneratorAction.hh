#ifndef PRIMARYGENERATORACTION_HH
#define PRIMARYGENERATORACTION_HH

#include "G4VUserPrimaryGeneratorAction.hh"
#include "globals.hh"
#include <memory>

namespace bxdecay0 { class decay0_generator; }
class DetectorConstruction;
class GeneratorConfig;

// Turns one BxDecay0 decay into Geant4 primaries. One instance per thread.
class PrimaryGeneratorAction : public G4VUserPrimaryGeneratorAction {
public:
    PrimaryGeneratorAction(const GeneratorConfig& config,
                           const DetectorConstruction& detector);
    ~PrimaryGeneratorAction() override;

    void GeneratePrimaries(G4Event* event) override;

    const G4String& Isotope() const { return fIsotope; }
    const G4String& Mode() const { return fMode; }
    G4double EsumMin() const { return fEsumMin; }
    // Number of unrestricted decays that one generated decay stands for.
    G4double ToAllEvents() const { return fToAllEvents; }

private:
    void Configure();

    const GeneratorConfig& fConfig;
    const DetectorConstruction& fDetector;
    std::unique_ptr<bxdecay0::decay0_generator> fDecay0;
    G4String fIsotope;
    G4String fMode;
    G4double fEsumMin = 0.0;
    G4double fToAllEvents = 1.0;
};

#endif

#ifndef ACTIONINITIALIZATION_HH
#define ACTIONINITIALIZATION_HH

#include "G4VUserActionInitialization.hh"
#include "DetectorConstruction.hh"
#include "GeneratorConfig.hh"

class ActionInitialization : public G4VUserActionInitialization {
public:
    explicit ActionInitialization(const DetectorConstruction& detector)
        : fDetector(detector) {}

    void Build() const override;
    void BuildForMaster() const override;

private:
    const DetectorConstruction& fDetector;
    GeneratorConfig fConfig;
};

#endif

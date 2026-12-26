#ifndef ACTIONINITIALIZATION_HH
#define ACTIONINITIALIZATION_HH

#include "G4VUserActionInitialization.hh"
#include "GeneratorConfig.hh"

class ActionInitialization : public G4VUserActionInitialization {
public:
    void Build() const override;
    void BuildForMaster() const override;

private:
    GeneratorConfig fConfig;
};

#endif

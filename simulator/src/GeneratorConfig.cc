#include "GeneratorConfig.hh"

#include "G4SystemOfUnits.hh"

GeneratorConfig::GeneratorConfig() {
    fMessenger = std::make_unique<G4GenericMessenger>(this, "/bb/", "Double beta decay generator");

    auto& isotopeCmd = fMessenger->DeclareProperty("isotope", isotope, "Decaying isotope, e.g. Ge76");
    isotopeCmd.command->SetToBeBroadcasted(false);

    auto& modeCmd = fMessenger->DeclareProperty("mode", mode, "Decay mode");
    modeCmd.SetCandidates("2nubb 0nubb");
    modeCmd.command->SetToBeBroadcasted(false);

    auto& esumCmd = fMessenger->DeclarePropertyWithUnit(
        "esumMin", "keV", esumMin, "2nubb: lowest summed electron energy to generate");
    esumCmd.SetRange("value >= 0");
    esumCmd.command->SetToBeBroadcasted(false);
}

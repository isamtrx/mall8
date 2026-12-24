using UnrealBuildTool;

public class Mall8Escalator : ModuleRules
{
    public Mall8Escalator(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        // MALL8_CORE
        PrivateIncludePaths.Add(ModuleDirectory);
        if (Target.Configuration != UnrealTargetConfiguration.Shipping) { PrivateDefinitions.Add("MALL8_DEV=1"); }
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore" });
    }
}

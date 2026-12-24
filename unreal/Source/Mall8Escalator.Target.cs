using UnrealBuildTool;

public class Mall8EscalatorTarget : TargetRules
{
    public Mall8EscalatorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("Mall8Escalator");
    }
}

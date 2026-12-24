using UnrealBuildTool;

public class Mall8EscalatorEditorTarget : TargetRules
{
    public Mall8EscalatorEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("Mall8Escalator");
    }
}

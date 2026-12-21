using UnrealBuildTool;
public class SafeFactoryUEEditorTarget : TargetRules
{
    public SafeFactoryUEEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("SafeFactoryUE");
    }
}

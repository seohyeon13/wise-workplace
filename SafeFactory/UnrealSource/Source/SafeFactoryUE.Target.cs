using UnrealBuildTool;
public class SafeFactoryUETarget : TargetRules
{
    public SafeFactoryUETarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("SafeFactoryUE");
    }
}

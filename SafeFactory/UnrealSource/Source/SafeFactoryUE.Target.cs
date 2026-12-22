using UnrealBuildTool;
public class SafeFactoryUETarget : TargetRules
{
    public SafeFactoryUETarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        // This deployment ships its complete local content with the executable.
        DisablePlugins.Add("LauncherChunkInstaller");
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("SafeFactoryUE");
    }
}

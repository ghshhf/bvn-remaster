param([string]$Action = "status")

$src = @'
using System;
using System.Runtime.InteropServices;

namespace VolCtl
{
    public enum EDataFlow { eRender, eCapture, eAll }
    public enum ERole { eConsole, eMultimedia, eCommunications }

    [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")]
    public class MMDeviceEnumerator { }

    [ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDeviceEnumerator
    {
        int EnumAudioEndpoints(EDataFlow dataFlow, int dwStateMask, out IMMDeviceCollection ppDevices);
        int GetDefaultAudioEndpoint(EDataFlow dataFlow, ERole role, out IMMDevice ppEndpoint);
        int GetDevice(string pwstrId, out IMMDevice ppDevice);
        int RegisterEndpointNotificationCallback(IntPtr pClient);
        int UnregisterEndpointNotificationCallback(IntPtr pClient);
    }

    [ComImport, Guid("0BD7A1BE-7A1A-44DB-8397-CC5392387B5E"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDeviceCollection
    {
        int GetCount(out uint pcDevices);
        int Item(uint nDevice, out IMMDevice ppDevice);
    }

    [ComImport, Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDevice
    {
        int Activate(ref Guid iid, int dwClsCtx, IntPtr pActivationParams, [MarshalAs(UnmanagedType.Interface)] out IAudioEndpointVolume ppInterface);
        int OpenPropertyStore(int stgmAccess, out IntPtr ppProperties);
        int GetId(out IntPtr ppstrId);
        int GetState(out int pdwState);
    }

    [ComImport, Guid("5CDF2C82-841E-4546-9722-0CF74078229A"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IAudioEndpointVolume
    {
        int RegisterControlChangeNotify(IntPtr pNotify);
        int UnregisterControlChangeNotify(IntPtr pNotify);
        int GetChannelCount(out uint pnChannelCount);
        int SetMasterVolumeLevel(float fLevelDB, ref Guid pguidEventContext);
        int SetMasterVolumeLevelScalar(float fLevel, ref Guid pguidEventContext);
        int GetMasterVolumeLevel(out float pfLevelDB);
        int GetMasterVolumeLevelScalar(out float pfLevel);
        int SetMute(bool bMute, ref Guid pguidEventContext);
        int GetMute(out bool pbMute);
    }

    public static class Ctrl
    {
        static IAudioEndpointVolume GetVol()
        {
            var e = (IMMDeviceEnumerator)(new MMDeviceEnumerator());
            IMMDevice dev;
            int hr = e.GetDefaultAudioEndpoint(EDataFlow.eRender, ERole.eConsole, out dev);
            if (hr != 0) throw new Exception("endpoint hr=" + hr);
            Guid iid = typeof(IAudioEndpointVolume).GUID;
            IAudioEndpointVolume vol;
            hr = dev.Activate(ref iid, 1, IntPtr.Zero, out vol);
            if (hr != 0) throw new Exception("activate hr=" + hr);
            return vol;
        }

        public static string Status()
        {
            var v = GetVol();
            bool muted; float level;
            v.GetMute(out muted);
            v.GetMasterVolumeLevelScalar(out level);
            return "mute=" + muted + " level=" + level.ToString("0.00");
        }

        public static string SetMute(bool mute)
        {
            var v = GetVol();
            Guid ctx = Guid.Empty;
            int hr = v.SetMute(mute, ref ctx);
            return "SetMute(" + mute + ") hr=" + hr + " -> " + Status();
        }
    }
}
'@
Add-Type -TypeDefinition $src -ErrorAction Stop

switch ($Action) {
    "status" { [VolCtl.Ctrl]::Status() }
    "mute"   { [VolCtl.Ctrl]::SetMute($true) }
    "unmute" { [VolCtl.Ctrl]::SetMute($false) }
}

$src = @'
using System;
using System.Runtime.InteropServices;

namespace AudioDiag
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
        int Activate(ref Guid iid, int dwClsCtx, IntPtr pActivationParams, out IntPtr ppInterface);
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
        int SetMute([MarshalAs(UnmanagedType.Bool)] bool bMute, ref Guid pguidEventContext);
        int GetMute(out int pbMute);
    }

    public static class Diag
    {
        public static string Run(bool doMute)
        {
            string r = "";
            try {
                var e = (IMMDeviceEnumerator)(new MMDeviceEnumerator());
                r += "step1 enumerator OK\n";
                IMMDevice dev;
                int hr = e.GetDefaultAudioEndpoint(EDataFlow.eRender, ERole.eConsole, out dev);
                r += "step2 endpoint hr=" + hr + "\n";
                Guid iid = typeof(IAudioEndpointVolume).GUID;
                IntPtr volPtr;
                hr = dev.Activate(ref iid, 1, IntPtr.Zero, out volPtr);
                r += "step3 activate hr=" + hr + " ptr=" + volPtr + "\n";
                var vol = (IAudioEndpointVolume)Marshal.GetTypedObjectForIUnknown(volPtr, typeof(IAudioEndpointVolume));
                r += "step4 typed object OK\n";
                int muted;
                hr = vol.GetMute(out muted);
                r += "step5 GetMute hr=" + hr + " mute=" + muted + "\n";
                if (doMute) {
                    Guid ctx = Guid.Empty;
                    hr = vol.SetMute(true, ref ctx);
                    r += "step6 SetMute(true) hr=" + hr + "\n";
                }
            } catch (Exception ex) {
                r += "EXCEPTION: " + ex.GetType().Name + " : " + ex.Message + "\n";
            }
            return r;
        }
    }
}
'@
Add-Type -TypeDefinition $src -ErrorAction Stop
[AudioDiag.Diag]::Run($true)

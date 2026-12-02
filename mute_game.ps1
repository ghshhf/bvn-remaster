param([int]$TargetPid = 0, [switch]$Unmute)

$src = @'
using System;
using System.Runtime.InteropServices;

namespace WinAudio2
{
    public enum EDataFlow { eRender, eCapture, eAll }
    public enum ERole { eConsole, eMultimedia, eCommunications }

    [Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDeviceEnumerator
    {
        int EnumAudioEndpoints(EDataFlow dataFlow, int dwStateMask, out IntPtr ppDevices);
        int GetDefaultAudioEndpoint(EDataFlow dataFlow, ERole role, out IntPtr ppEndpoint);
        int GetDevice(string pwstrId, out IntPtr ppDevice);
        int RegisterEndpointNotificationCallback(IntPtr pClient);
        int UnregisterEndpointNotificationCallback(IntPtr pClient);
    }

    [Guid("0BD7A1BE-7A1A-44DB-8397-CC5392387B5E"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDeviceCollection
    {
        int GetCount(out uint pcDevices);
        int Item(uint nDevice, out IntPtr ppDevice);
    }

    [Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDevice
    {
        int Activate(ref Guid iid, int dwClsCtx, IntPtr pActivationParams, out IntPtr ppInterface);
        int OpenPropertyStore(int stgmAccess, out IntPtr ppProperties);
        int GetId(out IntPtr ppstrId);
        int GetState(out int pdwState);
    }

    [Guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IAudioSessionManager2
    {
        int GetAudioSessionControl(ref Guid AudioSessionGuid, int StreamFlags, out IntPtr SessionControl);
        int GetSimpleAudioVolume(ref Guid AudioSessionGuid, int StreamFlags, out IntPtr AudioVolume);
        int GetSessionEnumerator(out IntPtr SessionEnum);
        int RegisterSessionNotification(IntPtr SessionNotification);
        int UnregisterSessionNotification(IntPtr SessionNotification);
        int RegisterDuckNotification(string sessionID, IntPtr duckNotification);
        int UnregisterDuckNotification(IntPtr duckNotification);
    }

    [Guid("E2CE1CF7-789F-499B-8F51-4D74E0A6C53E"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IAudioSessionEnumerator
    {
        int GetCount(out int SessionCount);
        int GetSession(int SessionCount, out IntPtr Session);
    }

    [Guid("F4B1A599-7266-4319-A8CA-E70ACB11E8CD"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IAudioSessionControl
    {
        int GetState(out int pRetVal);
        int GetDisplayName(out IntPtr pRetVal);
        int SetDisplayName(string Value, ref Guid EventContext);
        int GetIconPath(out IntPtr pRetVal);
        int SetIconPath(string Value, ref Guid EventContext);
        int GetGroupingParam(out Guid pRetVal);
        int SetGroupingParam(ref Guid GroupingParam, ref Guid EventContext);
        int RegisterAudioSessionNotification(IntPtr NewNotifications);
        int UnregisterAudioSessionNotification(IntPtr NewNotifications);
    }

    [Guid("BFB7FF88-7239-4FC9-8FA2-07C950BE9C6D"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IAudioSessionControl2 : IAudioSessionControl
    {
        int GetSessionIdentifier(out IntPtr pRetVal);
        int GetSessionInstanceIdentifier(out IntPtr pRetVal);
        int GetProcessId(out uint pRetVal);
        int IsSystemSoundsSession();
        int SetDuckingPreference(bool optOut);
    }

    [Guid("87CE5498-68D6-44E5-9215-6DA47EF883D8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface ISimpleAudioVolume
    {
        int SetMasterVolume(float fLevel, ref Guid EventContext);
        int GetMasterVolume(out float pfLevel);
        int SetMute(bool bMute, ref Guid EventContext);
        int GetMute(out bool pbMute);
    }

    public static class AudioMute
    {
        static IMMDeviceEnumerator GetEnum()
        {
            object o = Activator.CreateInstance(Type.GetTypeFromCLSID(new Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")));
            return (IMMDeviceEnumerator)o;
        }

        public static string List()
        {
            var e = GetEnum();
            IntPtr devPtr;
            int hr = e.GetDefaultAudioEndpoint(EDataFlow.eRender, ERole.eConsole, out devPtr);
            if (hr != 0) return "GetDefaultAudioEndpoint hr=" + hr;
            var dev = (IMMDevice)Marshal.GetTypedObjectForIUnknown(devPtr, typeof(IMMDevice));
            Guid iid = typeof(IAudioSessionManager2).GUID;
            IntPtr mgrPtr;
            hr = dev.Activate(ref iid, 1, IntPtr.Zero, out mgrPtr);
            if (hr != 0) return "Activate hr=" + hr;
            var mgr = (IAudioSessionManager2)Marshal.GetTypedObjectForIUnknown(mgrPtr, typeof(IAudioSessionManager2));
            IntPtr enumPtr;
            hr = mgr.GetSessionEnumerator(out enumPtr);
            if (hr != 0) return "GetSessionEnumerator hr=" + hr;
            var ses = (IAudioSessionEnumerator)Marshal.GetTypedObjectForIUnknown(enumPtr, typeof(IAudioSessionEnumerator));
            int count;
            ses.GetCount(out count);
            string r = "sessions=" + count + "\n";
            for (int i = 0; i < count; i++)
            {
                IntPtr ctlPtr;
                ses.GetSession(i, out ctlPtr);
                var ctl2 = (IAudioSessionControl2)Marshal.GetTypedObjectForIUnknown(ctlPtr, typeof(IAudioSessionControl2));
                uint pid;
                ctl2.GetProcessId(out pid);
                IntPtr namePtr;
                ctl2.GetDisplayName(out namePtr);
                string name = namePtr == IntPtr.Zero ? "" : Marshal.PtrToStringUni(namePtr);
                IntPtr volPtr;
                // QueryInterface ISimpleAudioVolume from same object
                Guid viid = typeof(ISimpleAudioVolume).GUID;
                int qhr = Marshal.QueryInterface(ctlPtr, ref viid, out volPtr);
                bool muted = false;
                if (qhr == 0)
                {
                    var vol = (ISimpleAudioVolume)Marshal.GetTypedObjectForIUnknown(volPtr, typeof(ISimpleAudioVolume));
                    vol.GetMute(out muted);
                }
                r += "[" + i + "] pid=" + pid + " mute=" + muted + " name=" + name + "\n";
            }
            return r;
        }

        public static string Mute(uint pid, bool mute)
        {
            var e = GetEnum();
            IntPtr devPtr;
            int hr = e.GetDefaultAudioEndpoint(EDataFlow.eRender, ERole.eConsole, out devPtr);
            if (hr != 0) return "GetDefaultAudioEndpoint hr=" + hr;
            var dev = (IMMDevice)Marshal.GetTypedObjectForIUnknown(devPtr, typeof(IMMDevice));
            Guid iid = typeof(IAudioSessionManager2).GUID;
            IntPtr mgrPtr;
            hr = dev.Activate(ref iid, 1, IntPtr.Zero, out mgrPtr);
            if (hr != 0) return "Activate hr=" + hr;
            var mgr = (IAudioSessionManager2)Marshal.GetTypedObjectForIUnknown(mgrPtr, typeof(IAudioSessionManager2));
            IntPtr enumPtr;
            hr = mgr.GetSessionEnumerator(out enumPtr);
            if (hr != 0) return "GetSessionEnumerator hr=" + hr;
            var ses = (IAudioSessionEnumerator)Marshal.GetTypedObjectForIUnknown(enumPtr, typeof(IAudioSessionEnumerator));
            int count;
            ses.GetCount(out count);
            int changed = 0;
            Guid ctx = Guid.Empty;
            for (int i = 0; i < count; i++)
            {
                IntPtr ctlPtr;
                ses.GetSession(i, out ctlPtr);
                var ctl2 = (IAudioSessionControl2)Marshal.GetTypedObjectForIUnknown(ctlPtr, typeof(IAudioSessionControl2));
                uint sessionPid;
                ctl2.GetProcessId(out sessionPid);
                if (sessionPid != pid) continue;
                IntPtr volPtr;
                Guid viid = typeof(ISimpleAudioVolume).GUID;
                int qhr = Marshal.QueryInterface(ctlPtr, ref viid, out volPtr);
                if (qhr != 0) continue;
                var vol = (ISimpleAudioVolume)Marshal.GetTypedObjectForIUnknown(volPtr, typeof(ISimpleAudioVolume));
                vol.SetMute(mute, ref ctx);
                changed++;
            }
            return "pid=" + pid + " mute=" + mute + " changed=" + changed + " total=" + count;
        }
    }
}
'@
Add-Type -TypeDefinition $src -ErrorAction Stop

if ($TargetPid -eq 0) {
    [WinAudio2.AudioMute]::List()
} else {
    [WinAudio2.AudioMute]::Mute([uint32]$TargetPid, (-not $Unmute))
}

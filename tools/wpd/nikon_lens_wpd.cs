// Read Nikon lens properties over PTP on stock Windows (no WinUSB/Zadig needed).
//
// The camera is usually bound to the Windows WPD/MTP driver, so libusb (pyusb) cannot
// claim it. Instead we drive the WPD MTP-extension commands
// (WPD_COMMAND_MTP_EXT_EXECUTE_COMMAND_WITH_DATA_TO_READ / READ_DATA / END_DATA_TRANSFER)
// to send PTP opcode 0x1015 (GetDevicePropValue) and read the response payload.
//
// Build (no SDK, no compiler install needed - .NET Framework ships csc.exe):
//   C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /platform:x64 /out:nikon_lens_wpd.exe nikon_lens_wpd.cs
//
// Run:
//   nikon_lens_wpd.exe D750 D0E0,D0E1,D0E2,D0E3,D0E4,D0E5,D0E6,5007,5008
//   (first argument = substring of the WPD friendly name; rest = hex property ids)
//
// Gotchas learned the hard way:
//   * PROPVARIANT must be 24 bytes on x64 ([StructLayout(Explicit, Size = 24)]); otherwise
//     native writes overflow the marshalled struct and GetAt/GetValue start failing with
//     0x80070490.
//   * WPD_COMMAND_MTP_EXT_READ_DATA requires WPD_PROPERTY_MTP_EXT_TRANSFER_DATA as an
//     INPUT buffer (VT_VECTOR|VT_UI1); without it the driver returns 0x80070490.
//   * WPD_PROPERTY_COMMON_HRESULT is VT_ERROR: read it with GetErrorValue, not
//     GetUnsignedIntegerValue.
//   * If a data phase is left unread (tool killed mid-transfer) the camera wedges for
//     about a minute: later commands fail with 0x8007001F until it recovers.
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

namespace NikonWpd
{
    [StructLayout(LayoutKind.Sequential, Pack = 4)]
    public struct PROPERTYKEY
    {
        public Guid fmtid;
        public uint pid;
        public PROPERTYKEY(Guid g, uint p) { fmtid = g; pid = p; }
    }

    [StructLayout(LayoutKind.Explicit, Size = 24)]
    public struct PROPVARIANT
    {
        [FieldOffset(0)] public ushort vt;
        [FieldOffset(8)] public uint ulVal;
        [FieldOffset(8)] public ulong ullVal;
        [FieldOffset(8)] public IntPtr ptr;
    }

    public static class K
    {
        public const int VT_UI4 = 19, VT_UI8 = 21, VT_LPWSTR = 31;
        public static Guid Cat = new Guid("4d545058-1a2e-4106-a357-771e0819fc56");
        public static PROPERTYKEY POpCode = new PROPERTYKEY(Cat, 1001);
        public static PROPERTYKEY POpsParams = new PROPERTYKEY(Cat, 1002);
        public static PROPERTYKEY PResponseCode = new PROPERTYKEY(Cat, 1003);
        public static PROPERTYKEY PTransferContext = new PROPERTYKEY(Cat, 1006);
        public static PROPERTYKEY PTotalSize = new PROPERTYKEY(Cat, 1007);
        public static PROPERTYKEY PNumBytesToRead = new PROPERTYKEY(Cat, 1008);
        public static PROPERTYKEY PNumBytesRead = new PROPERTYKEY(Cat, 1009);
        public static PROPERTYKEY PTransferData = new PROPERTYKEY(Cat, 1012);
        public static Guid Common = new Guid("f0422a9c-5dc8-4440-b5bd-5df28835658a");
        public static PROPERTYKEY PCommonCategory = new PROPERTYKEY(Common, 1001);
        public static PROPERTYKEY PCommonCommandId = new PROPERTYKEY(Common, 1002);
        public static PROPERTYKEY PCommonHresult = new PROPERTYKEY(Common, 1003);
        public static Guid Client = new Guid("204d9f0c-2292-4080-9f42-40664e70f859");
        public static PROPERTYKEY PClientName = new PROPERTYKEY(Client, 2);
        public static PROPERTYKEY PClientMajor = new PROPERTYKEY(Client, 3);
        public static PROPERTYKEY PClientMinor = new PROPERTYKEY(Client, 4);
        public static Guid CLSID_Mgr = new Guid("0af10cec-2ecd-4b92-9581-34f6ae0637f3");
        public static Guid CLSID_Dev = new Guid("728a21c5-3d9e-48d7-9810-864848f0f404");
        public static Guid CLSID_Values = new Guid("0c15d503-d017-47ce-9016-7b3f978721cc");
        public static Guid CLSID_Coll = new Guid("08a99e2f-6d6d-4b80-af5a-baf2bcbe4cb9");
    }

    [ComImport, Guid("6848f6f2-3155-4f86-b6f5-263eeeab3143"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IPortableDeviceValues
    {
        [PreserveSig] int GetCount(out uint pcelt);
        [PreserveSig] int GetAt(uint index, out PROPERTYKEY pKey, out PROPVARIANT pValue);
        [PreserveSig] int SetValue(ref PROPERTYKEY key, ref PROPVARIANT pValue);
        [PreserveSig] int GetValue(ref PROPERTYKEY key, out PROPVARIANT pValue);
        [PreserveSig] int SetStringValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.LPWStr)] string Value);
        [PreserveSig] int GetStringValue(ref PROPERTYKEY key, out IntPtr pValue);
        [PreserveSig] int SetUnsignedIntegerValue(ref PROPERTYKEY key, uint Value);
        [PreserveSig] int GetUnsignedIntegerValue(ref PROPERTYKEY key, out uint pValue);
        [PreserveSig] int SetSignedIntegerValue(ref PROPERTYKEY key, int Value);
        [PreserveSig] int GetSignedIntegerValue(ref PROPERTYKEY key, out int pValue);
        [PreserveSig] int SetUnsignedLargeIntegerValue(ref PROPERTYKEY key, ulong Value);
        [PreserveSig] int GetUnsignedLargeIntegerValue(ref PROPERTYKEY key, out ulong pValue);
        [PreserveSig] int SetSignedLargeIntegerValue(ref PROPERTYKEY key, long Value);
        [PreserveSig] int GetSignedLargeIntegerValue(ref PROPERTYKEY key, out long pValue);
        [PreserveSig] int SetFloatValue(ref PROPERTYKEY key, float Value);
        [PreserveSig] int GetFloatValue(ref PROPERTYKEY key, out float pValue);
        [PreserveSig] int SetErrorValue(ref PROPERTYKEY key, int Value);
        [PreserveSig] int GetErrorValue(ref PROPERTYKEY key, out int pValue);
        [PreserveSig] int SetKeyValue(ref PROPERTYKEY key, ref PROPERTYKEY Value);
        [PreserveSig] int GetKeyValue(ref PROPERTYKEY key, out PROPERTYKEY pValue);
        [PreserveSig] int SetBoolValue(ref PROPERTYKEY key, int Value);
        [PreserveSig] int GetBoolValue(ref PROPERTYKEY key, out int pValue);
        [PreserveSig] int SetIUnknownValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.IUnknown)] object pValue);
        [PreserveSig] int GetIUnknownValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.IUnknown)] out object ppValue);
        [PreserveSig] int SetGuidValue(ref PROPERTYKEY key, ref Guid Value);
        [PreserveSig] int GetGuidValue(ref PROPERTYKEY key, out Guid pValue);
        [PreserveSig] int SetBufferValue(ref PROPERTYKEY key, byte[] pValue, uint cbValue);
        [PreserveSig] int GetBufferValue(ref PROPERTYKEY key, out IntPtr ppValue, out uint pcbValue);
        [PreserveSig] int SetIPortableDeviceValuesValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.Interface)] IPortableDeviceValues pValue);
        [PreserveSig] int GetIPortableDeviceValuesValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.Interface)] out IPortableDeviceValues ppValue);
        [PreserveSig] int SetIPortableDevicePropVariantCollectionValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.Interface)] IPortableDevicePropVariantCollection pValue);
        [PreserveSig] int GetIPortableDevicePropVariantCollectionValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.Interface)] out IPortableDevicePropVariantCollection ppValue);
        void SetIPortableDeviceValuesCollectionValue();
        void GetIPortableDeviceValuesCollectionValue();
        [PreserveSig] int RemoveValue(ref PROPERTYKEY key);
        void CopyValuesFromPropertyStore();
        void CopyValuesToPropertyStore();
        [PreserveSig] int Clear();
    }

    [ComImport, Guid("89b2e422-4f1b-4316-bcef-a44afea83eb3"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IPortableDevicePropVariantCollection
    {
        [PreserveSig] int GetCount(out uint pcelt);
        [PreserveSig] int GetAt(uint index, out PROPVARIANT pValue);
        [PreserveSig] int Add(ref PROPVARIANT pValue);
        [PreserveSig] int GetType(out ushort pvt);
        [PreserveSig] int ChangeType(ushort vt);
        [PreserveSig] int Clear();
        [PreserveSig] int RemoveAt(uint index);
    }

    [ComImport, Guid("a1567595-4c2f-4574-a6fa-ecef917b9a40"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IPortableDeviceManager
    {
        [PreserveSig] int GetDevices(IntPtr pPnPDeviceIDs, ref uint pcPnPDeviceIDs);
        [PreserveSig] int RefreshDeviceList();
        [PreserveSig] int GetDeviceFriendlyName([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, IntPtr pDeviceFriendlyName, ref uint pcchDeviceFriendlyName);
        [PreserveSig] int GetDeviceDescription([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, IntPtr pDeviceDescription, ref uint pcchDeviceDescription);
        [PreserveSig] int GetDeviceManufacturer([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, IntPtr pDeviceManufacturer, ref uint pcchDeviceManufacturer);
        [PreserveSig] int GetDeviceProperty([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, ref PROPERTYKEY pKey, out PROPVARIANT pValue);
        [PreserveSig] int GetPrivateDevices(IntPtr pPnPDeviceIDs, ref uint pcPnPDeviceIDs);
    }

    [ComImport, Guid("625e2df8-6392-4cf0-9ad1-3cfa5f17775c"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IPortableDevice
    {
        [PreserveSig] int Open([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, [MarshalAs(UnmanagedType.Interface)] IPortableDeviceValues pClientInfo);
        [PreserveSig] int SendCommand(uint dwFlags, [MarshalAs(UnmanagedType.Interface)] IPortableDeviceValues pParameters, [MarshalAs(UnmanagedType.Interface)] out IPortableDeviceValues ppResults);
        void Content();
        void Capabilities();
        void Cancel();
        [PreserveSig] int Close();
        void Advise();
        void Unadvise();
        void GetPnPDeviceID();
    }

    public static class Program
    {
        const int MAX_PATH = 260;

        static IPortableDeviceValues NewValues() { return (IPortableDeviceValues)Activator.CreateInstance(Type.GetTypeFromCLSID(K.CLSID_Values)); }
        static IPortableDevicePropVariantCollection NewColl() { return (IPortableDevicePropVariantCollection)Activator.CreateInstance(Type.GetTypeFromCLSID(K.CLSID_Coll)); }

        static void SetU32(IPortableDeviceValues v, PROPERTYKEY key, uint val)
        {
            int hr = v.SetUnsignedIntegerValue(ref key, val);
            if (hr != 0) throw new Exception("SetU32 0x" + hr.ToString("X8"));
        }

        static bool TryU32(IPortableDeviceValues v, PROPERTYKEY key, out uint val)
        {
            int hrc;
            val = 0;
            int hr = v.GetUnsignedIntegerValue(ref key, out val);
            return hr == 0;
        }

        static bool TryErr(IPortableDeviceValues v, PROPERTYKEY key, out int val)
        {
            return v.GetErrorValue(ref key, out val) == 0;
        }

        static void SetGuid(IPortableDeviceValues v, PROPERTYKEY key, Guid g)
        {
            int hr = v.SetGuidValue(ref key, ref g);
            if (hr != 0) throw new Exception("SetGuid 0x" + hr.ToString("X8"));
        }

        static bool Read(IPortableDevice dev, uint opcode, uint param, out byte[] data, out uint mptResp)
        {
            data = new byte[0];
            mptResp = 0;
            var p = NewValues();
            SetGuid(p, K.PCommonCategory, K.Cat);
            SetU32(p, K.PCommonCommandId, 13);
            SetU32(p, K.POpCode, opcode);
            var coll = NewColl();
            var pv = new PROPVARIANT(); pv.vt = K.VT_UI4; pv.ulVal = param;
            coll.Add(ref pv);
            p.SetIPortableDevicePropVariantCollectionValue(ref K.POpsParams, coll);

            IPortableDeviceValues res;
            int hs = dev.SendCommand(0, p, out res); if (hs != 0 || res == null) { Console.WriteLine("    [exec send hr=0x{0:X8}]", hs); return false; }
            int drv;
            int ev; if (TryErr(res, K.PCommonHresult, out ev) && ev != 0) { Console.WriteLine("    [exec drv hr=0x{0:X8}]", ev); return false; }

            IntPtr ps;
            uint totalSize = 0;
            PROPVARIANT tv;
            if (res.GetValue(ref K.PTotalSize, out tv) == 0 && tv.vt == K.VT_UI8) totalSize = (uint)tv.ullVal;

            string ctx = null;
            if (res.GetStringValue(ref K.PTransferContext, out ps) == 0 && ps != IntPtr.Zero)
            {
                ctx = Marshal.PtrToStringUni(ps);
                Marshal.FreeCoTaskMem(ps);
            }
            if (ctx == null) { Console.WriteLine("    [no context]"); return false; }

            var buf = new List<byte>();
            if (totalSize > 0)
            {
                var r = NewValues();
                SetGuid(r, K.PCommonCategory, K.Cat);
                SetU32(r, K.PCommonCommandId, 15);
                var ck = K.PTransferContext;
                r.SetStringValue(ref ck, ctx);
                SetU32(r, K.PNumBytesToRead, totalSize);
                r.SetBufferValue(ref K.PTransferData, new byte[totalSize], totalSize);
                IPortableDeviceValues rr;
                if (dev.SendCommand(0, r, out rr) != 0 || rr == null) return false;
                uint drv2;
                int ev2; if (TryErr(rr, K.PCommonHresult, out ev2) && ev2 != 0) { Console.WriteLine("    [read drv hr=0x{0:X8}]", ev2); return false; }
                IntPtr pd; uint cb;
                if (rr.GetBufferValue(ref K.PTransferData, out pd, out cb) == 0 && cb > 0)
                {
                    byte[] tmp = new byte[cb];
                    Marshal.Copy(pd, tmp, 0, (int)cb);
                    buf.AddRange(tmp);
                    Marshal.FreeCoTaskMem(pd);
                }
            }

            var e = NewValues();
            SetGuid(e, K.PCommonCategory, K.Cat);
            SetU32(e, K.PCommonCommandId, 17);
            var ek = K.PTransferContext;
            e.SetStringValue(ref ek, ctx);
            IPortableDeviceValues er;
            if (dev.SendCommand(0, e, out er) == 0 && er != null)
                TryU32(er, K.PResponseCode, out mptResp);

            data = buf.ToArray();
            return true;
        }

        static string Hex(byte[] b)
        {
            var sb = new StringBuilder();
            foreach (var x in b) sb.Append(x.ToString("X2")).Append(' ');
            return sb.ToString().Trim();
        }

        static void Main(string[] args)
        {
            CoInitializeEx(IntPtr.Zero, 2);
            var mgr = (IPortableDeviceManager)Activator.CreateInstance(Type.GetTypeFromCLSID(K.CLSID_Mgr));
            uint count = 0;
            mgr.GetDevices(IntPtr.Zero, ref count);
            if (count == 0) { Console.WriteLine("no WPD devices"); return; }
            IntPtr arr = Marshal.AllocHGlobal((int)count * IntPtr.Size);
            for (int i = 0; i < count; i++) Marshal.WriteIntPtr(arr, i * IntPtr.Size, Marshal.AllocHGlobal(MAX_PATH * 2));
            mgr.GetDevices(arr, ref count);
            string id = null;
            for (int i = 0; i < count; i++)
            {
                string s = Marshal.PtrToStringUni(Marshal.ReadIntPtr(arr, i * IntPtr.Size));
                string fname = "";
                IntPtr nb = Marshal.AllocHGlobal(MAX_PATH * 2); uint n = MAX_PATH;
                if (mgr.GetDeviceFriendlyName(s, nb, ref n) == 0) fname = Marshal.PtrToStringUni(nb);
                Marshal.FreeHGlobal(nb);
                if (args.Length == 0 || fname.IndexOf(args[0], StringComparison.OrdinalIgnoreCase) >= 0) id = s;
                Console.WriteLine("# device {0}", fname);
            }
            if (id == null) id = Marshal.PtrToStringUni(Marshal.ReadIntPtr(arr, 0));

            var dev = (IPortableDevice)Activator.CreateInstance(Type.GetTypeFromCLSID(K.CLSID_Dev));
            var ci = NewValues();
            var nm = K.PClientName; ci.SetStringValue(ref nm, "nikon-lens-reader");
            var mj = K.PClientMajor; ci.SetUnsignedIntegerValue(ref mj, 1);
            var mn = K.PClientMinor; ci.SetUnsignedIntegerValue(ref mn, 0);
            int hr = dev.Open(id, ci);
            Console.WriteLine("# open hr=0x{0:X8}", hr);
            if (hr != 0) return;

            var props = new List<uint>();
            foreach (var a in args[1].Split(',')) props.Add(Convert.ToUInt32(a, 16));

            foreach (var pid in props)
            {
                byte[] data; uint resp;
                bool ok = Read(dev, 0x1015, pid, out data, out resp); if (!ok) { System.Threading.Thread.Sleep(400); ok = Read(dev, 0x1015, pid, out data, out resp); }
                if (!ok) { Console.WriteLine("0x{0:X4}: FAILED", pid); continue; }
                Console.WriteLine("0x{0:X4}: resp=0x{1:X4} len={2} hex={3}", pid, resp, data.Length, Hex(data));
            }
            dev.Close();
        }

        [DllImport("ole32.dll")]
        static extern int CoInitializeEx(IntPtr pvReserved, uint dwCoInit);
    }
}




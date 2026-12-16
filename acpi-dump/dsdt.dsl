/*
 * Intel ACPI Component Architecture
 * AML/ASL+ Disassembler version 20260930 (64-bit version)
 * Copyright (c) 2000 - 2026 Intel Corporation
 * 
 * Disassembling to symbolic ASL+ operators
 *
 * Disassembly of acpi-dump/dsdt.dat
 *
 * Original Table Header:
 *     Signature        "DSDT"
 *     Length           0x000112DB (70363)
 *     Revision         0x02
 *     Checksum         0x8E
 *     OEM ID           "HONOR"
 *     OEM Table ID     "EDK2    "
 *     OEM Revision     0x00000002 (2)
 *     Compiler ID      "ACPI"
 *     Compiler Version 0x00040000 (262144)
 */
DefinitionBlock ("", "DSDT", 2, "HONOR", "EDK2    ", 0x00000002)
{
    External (_SB_.ALIB, MethodObj)    // 2 Arguments
    External (_SB_.APTS, MethodObj)    // 1 Arguments
    External (_SB_.AWAK, MethodObj)    // 1 Arguments
    External (_SB_.PCI0.GFX0.VGA_.LCD_, DeviceObj)
    External (_SB_.PCI0.LPC0.EC0_.ECCC, MethodObj)    // 4 Arguments
    External (_SB_.PCI0.VGA_.LCD_, DeviceObj)
    External (_SB_.TPM2.PTS_, MethodObj)    // 1 Arguments
    External (_SB_.WMI1, DeviceObj)
    External (AFN4, MethodObj)    // 1 Arguments
    External (AFN7, MethodObj)    // 1 Arguments
    External (DAIN, UnknownObj)
    External (DAOU, UnknownObj)
    External (DIN2, UnknownObj)
    External (DOU2, UnknownObj)
    External (M000, MethodObj)    // 1 Arguments
    External (M017, MethodObj)    // 6 Arguments
    External (M019, MethodObj)    // 4 Arguments
    External (M020, MethodObj)    // 5 Arguments
    External (M037, DeviceObj)
    External (M046, IntObj)
    External (M050, DeviceObj)
    External (M051, DeviceObj)
    External (M052, DeviceObj)
    External (M053, DeviceObj)
    External (M054, DeviceObj)
    External (M055, DeviceObj)
    External (M056, DeviceObj)
    External (M057, DeviceObj)
    External (M058, DeviceObj)
    External (M059, DeviceObj)
    External (M062, DeviceObj)
    External (M068, DeviceObj)
    External (M069, DeviceObj)
    External (M070, DeviceObj)
    External (M071, DeviceObj)
    External (M072, DeviceObj)
    External (M074, DeviceObj)
    External (M075, DeviceObj)
    External (M076, DeviceObj)
    External (M077, DeviceObj)
    External (M078, DeviceObj)
    External (M079, DeviceObj)
    External (M080, DeviceObj)
    External (M081, DeviceObj)
    External (M082, FieldUnitObj)
    External (M083, FieldUnitObj)
    External (M084, FieldUnitObj)
    External (M085, FieldUnitObj)
    External (M086, FieldUnitObj)
    External (M087, FieldUnitObj)
    External (M088, FieldUnitObj)
    External (M089, FieldUnitObj)
    External (M090, FieldUnitObj)
    External (M091, FieldUnitObj)
    External (M092, FieldUnitObj)
    External (M093, FieldUnitObj)
    External (M094, FieldUnitObj)
    External (M095, FieldUnitObj)
    External (M096, FieldUnitObj)
    External (M097, FieldUnitObj)
    External (M098, FieldUnitObj)
    External (M099, FieldUnitObj)
    External (M100, FieldUnitObj)
    External (M101, FieldUnitObj)
    External (M102, FieldUnitObj)
    External (M103, FieldUnitObj)
    External (M104, FieldUnitObj)
    External (M105, FieldUnitObj)
    External (M106, FieldUnitObj)
    External (M107, FieldUnitObj)
    External (M108, FieldUnitObj)
    External (M109, FieldUnitObj)
    External (M110, FieldUnitObj)
    External (M115, BuffObj)
    External (M116, BuffFieldObj)
    External (M117, BuffFieldObj)
    External (M118, BuffFieldObj)
    External (M119, BuffFieldObj)
    External (M120, BuffFieldObj)
    External (M122, FieldUnitObj)
    External (M127, DeviceObj)
    External (M128, FieldUnitObj)
    External (M131, FieldUnitObj)
    External (M132, FieldUnitObj)
    External (M133, FieldUnitObj)
    External (M134, FieldUnitObj)
    External (M135, FieldUnitObj)
    External (M136, FieldUnitObj)
    External (M220, FieldUnitObj)
    External (M221, FieldUnitObj)
    External (M226, FieldUnitObj)
    External (M227, DeviceObj)
    External (M229, FieldUnitObj)
    External (M231, FieldUnitObj)
    External (M233, FieldUnitObj)
    External (M235, FieldUnitObj)
    External (M23A, FieldUnitObj)
    External (M251, FieldUnitObj)
    External (M280, FieldUnitObj)
    External (M290, FieldUnitObj)
    External (M29A, FieldUnitObj)
    External (M310, FieldUnitObj)
    External (M31C, FieldUnitObj)
    External (M320, FieldUnitObj)
    External (M321, FieldUnitObj)
    External (M322, FieldUnitObj)
    External (M323, FieldUnitObj)
    External (M324, FieldUnitObj)
    External (M325, FieldUnitObj)
    External (M326, FieldUnitObj)
    External (M327, FieldUnitObj)
    External (M328, FieldUnitObj)
    External (M329, DeviceObj)
    External (M32A, DeviceObj)
    External (M32B, DeviceObj)
    External (M330, DeviceObj)
    External (M331, FieldUnitObj)
    External (M378, FieldUnitObj)
    External (M379, FieldUnitObj)
    External (M380, FieldUnitObj)
    External (M381, FieldUnitObj)
    External (M382, FieldUnitObj)
    External (M383, FieldUnitObj)
    External (M384, FieldUnitObj)
    External (M385, FieldUnitObj)
    External (M386, FieldUnitObj)
    External (M387, FieldUnitObj)
    External (M388, FieldUnitObj)
    External (M389, FieldUnitObj)
    External (M390, FieldUnitObj)
    External (M391, FieldUnitObj)
    External (M392, FieldUnitObj)
    External (M404, BuffObj)
    External (M408, MutexObj)
    External (M414, FieldUnitObj)
    External (M444, FieldUnitObj)
    External (M449, FieldUnitObj)
    External (M453, FieldUnitObj)
    External (M454, FieldUnitObj)
    External (M455, FieldUnitObj)
    External (M456, FieldUnitObj)
    External (M457, FieldUnitObj)
    External (M460, MethodObj)    // 7 Arguments
    External (M4C0, FieldUnitObj)
    External (M4F0, FieldUnitObj)
    External (M600, MethodObj)    // 2 Arguments
    External (M601, MethodObj)    // 6 Arguments
    External (M610, FieldUnitObj)
    External (M620, FieldUnitObj)
    External (M631, FieldUnitObj)
    External (M652, FieldUnitObj)
    External (MPTS, MethodObj)    // 1 Arguments
    External (MWAK, MethodObj)    // 1 Arguments

    OperationRegion (SPRT, SystemIO, 0xB0, 0x02)
    Field (SPRT, ByteAcc, Lock, Preserve)
    {
        SSMP,   8
    }

    Method (WSSL, 2, Serialized)
    {
        Switch (ToInteger (Arg0))
        {
            Case (Zero)
            {
                Switch (ToInteger (Arg1))
                {
                    Case (0x03)
                    {
                        SCMD ()
                        MP80 (0x1053)
                    }
                    Case (0x04)
                    {
                        SCMD ()
                        MP80 (0x1054)
                    }
                    Case (0x05)
                    {
                        SCMD ()
                        MP80 (0x1055)
                    }

                }
            }
            Case (One)
            {
                Switch (ToInteger (Arg1))
                {
                    Case (0x03)
                    {
                        WD80 (0x1093)
                    }
                    Case (0x04)
                    {
                        WD80 (0x1094)
                    }
                    Case (0x05)
                    {
                        WD80 (0x1095)
                    }

                }
            }
            Case (0x02)
            {
                Switch (ToInteger (Arg1))
                {
                    Case (0x03)
                    {
                        WD80 (0x10E3)
                    }
                    Case (0x04)
                    {
                        WD80 (0x10E4)
                    }
                    Case (0x05)
                    {
                        WD80 (0x10E5)
                    }

                }
            }
            Case (0x03)
            {
                Switch (ToInteger (Arg1))
                {
                    Case (0x03)
                    {
                        WD80 (0x10F3)
                    }
                    Case (0x04)
                    {
                        WD80 (0x10F4)
                    }
                    Case (0x05)
                    {
                        WD80 (0x10F5)
                    }

                }
            }

        }
    }

    Method (RCMD, 1, Serialized)
    {
        OperationRegion (CMOS, SystemIO, 0x72, 0x02)
        Field (CMOS, AnyAcc, NoLock, Preserve)
        {
            HIND,   8, 
            HDAT,   8
        }

        HIND = Arg0
        Local0 = HDAT /* \RCMD.HDAT */
        Return (Local0)
    }

    Method (WCMD, 2, Serialized)
    {
        OperationRegion (CMOS, SystemIO, 0x72, 0x02)
        Field (CMOS, AnyAcc, NoLock, Preserve)
        {
            HIND,   8, 
            HDAT,   8
        }

        HIND = Arg0
        HDAT = Arg1
    }

    Method (MCMD, 1, Serialized)
    {
        WCMD (0xF2, RCMD (0xF0))
        WCMD (0xF3, RCMD (0xF1))
        WCMD (0xF0, (Arg0 & 0xFF))
        Local0 = (Arg0 >> 0x08)
        WCMD (0xF1, Local0)
    }

    Method (SCMD, 0, Serialized)
    {
        WCMD (0xF8, RCMD (0xF0))
        WCMD (0xF9, RCMD (0xF1))
        WCMD (0xFA, RCMD (0xF2))
        WCMD (0xFB, RCMD (0xF3))
        WCMD (0xFC, RCMD (0xF4))
        WCMD (0xFD, RCMD (0xF5))
        WCMD (0xFE, RCMD (0xF6))
        WCMD (0xFF, RCMD (0xF7))
    }

    Method (MMMD, 1, Serialized)
    {
        WCMD (0xF2, (Arg0 & 0xFF))
        Local0 = (Arg0 >> 0x08)
        WCMD (0xF3, Local0)
    }

    Method (MPMD, 1, Serialized)
    {
        WCMD (0xF0, (Arg0 & 0xFF))
        Local0 = (Arg0 >> 0x08)
        WCMD (0xF1, Local0)
    }

    Method (OD80, 1, Serialized)
    {
        OperationRegion (PRT0, SystemIO, 0x80, 0x02)
        Field (PRT0, WordAcc, Lock, Preserve)
        {
            P80B,   16
        }

        MCMD (Arg0)
        P80B = Arg0
    }

    Method (WD80, 1, Serialized)
    {
        OperationRegion (PRT0, SystemIO, 0x80, 0x02)
        Field (PRT0, WordAcc, Lock, Preserve)
        {
            P80B,   16
        }

        MMMD (Arg0)
        P80B = Arg0
    }

    Method (MP80, 1, Serialized)
    {
        OperationRegion (PRT0, SystemIO, 0x80, 0x02)
        Field (PRT0, WordAcc, Lock, Preserve)
        {
            P80B,   16
        }

        MPMD (Arg0)
        P80B = Arg0
    }

    Method (HSMI, 0, NotSerialized)
    {
        SSMP = 0xC1
    }

    Method (GEAG, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        CreateByteField (BUFF, One, IOS1)
        CreateByteField (BUFF, 0x02, IOS2)
        CreateByteField (BUFF, 0x03, IOS3)
        CreateByteField (BUFF, 0x04, IOS4)
        CreateByteField (BUFF, 0x05, IOS5)
        CreateByteField (BUFF, 0x06, IOS6)
        CreateByteField (BUFF, 0x07, IOS7)
        CreateByteField (BUFF, 0x08, IOS8)
        CreateByteField (BUFF, 0x09, IOS9)
        CreateByteField (BUFF, 0x0A, IOSA)
        CreateByteField (BUFF, 0x0B, IOSB)
        CreateByteField (BUFF, 0x0C, IOSC)
        CreateByteField (BUFF, 0x0D, IOSD)
        IOS1 = \_SB.PCI0.LPC0.EC0.RDER (0x1601)
        IOS2 = \_SB.PCI0.LPC0.EC0.RDER (0x1602)
        IOS3 = \_SB.PCI0.LPC0.EC0.RDER (0x1603)
        IOS4 = \_SB.PCI0.LPC0.EC0.RDER (0x1604)
        IOS5 = \_SB.PCI0.LPC0.EC0.RDER (0x1605)
        IOS6 = \_SB.PCI0.LPC0.EC0.RDER (0x1606)
        IOS7 = \_SB.PCI0.LPC0.EC0.RDER (0x1607)
        IOS8 = \_SB.PCI0.LPC0.EC0.RDER (0x1608)
        IOS9 = \_SB.PCI0.LPC0.EC0.RDER (0x1609)
        IOSA = \_SB.PCI0.LPC0.EC0.RDER (0x160A)
        IOSB = \_SB.PCI0.LPC0.EC0.RDER (0x160B)
        IOSC = \_SB.PCI0.LPC0.EC0.RDER (0x160C)
        IOSD = \_SB.PCI0.LPC0.EC0.RDER (0x160D)
        Return (BUFF) /* \GEAG.BUFF */
    }

    Method (GESL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, ESCS)
        CreateByteField (BUFF, 0x02, ELCC)
        CreateByteField (BUFF, 0x03, LCCL)
        CreateByteField (BUFF, 0x04, LCCH)
        STAT = Zero
        If ((\_SB.PCI0.LPC0.EC0.RDER (0x0470) == 0x10))
        {
            ESCS = One
        }
        Else
        {
            ESCS = Zero
        }

        Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x047D) << 0x08)
        Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x047C) | Local1)
        Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0397) << 0x08)
        Local3 = (\_SB.PCI0.LPC0.EC0.RDER (0x0396) | Local1)
        If ((Local2 == Local3))
        {
            ELCC = Zero
        }
        Else
        {
            ELCC = One
        }

        If ((ELCC == Zero))
        {
            LCCL = Zero
            LCCH = Zero
        }
        Else
        {
            LCCL = \_SB.PCI0.LPC0.EC0.RDER (0x047C)
            LCCH = \_SB.PCI0.LPC0.EC0.RDER (0x047D)
        }

        Return (BUFF) /* \GESL.BUFF */
    }

    Method (GVER, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        Local0 = Arg0
        CreateByteField (BUFF, Zero, STAT)
        CreateWordField (BUFF, One, BMJV)
        CreateWordField (BUFF, 0x03, BMNV)
        STAT = Zero
        BMJV = 0x04
        BMNV = Zero
        Return (BUFF) /* \GVER.BUFF */
    }

    Method (GTSI, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        Local0 = Arg0
        CreateByteField (BUFF, Zero, STAT)
        CreateQWordField (BUFF, One, TSIN)
        STAT = Zero
        TSIN = 0x000008000000C9A1
        Return (BUFF) /* \GTSI.BUFF */
    }

    Method (GTMP, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (Arg0, 0x02, SNUM)
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, SIGN)
        CreateByteField (BUFF, 0x02, TEM1)
        CreateByteField (BUFF, 0x03, TEM2)
        STAT = Zero
        Switch (ToInteger (SNUM))
        {
            Case (Zero)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.TP00
                If ((Local0 & 0x80))
                {
                    SIGN = One
                    Local0 ^= 0xFF
                    Local0 += One
                }

                TEM1 = Local0
            }
            Case (0x05)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.TP08
                If ((Local0 & 0x80))
                {
                    SIGN = One
                    Local0 ^= 0xFF
                    Local0 += One
                }

                TEM1 = Local0
            }
            Case (0x07)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.TP02
                If ((Local0 & 0x80))
                {
                    SIGN = One
                    Local0 ^= 0xFF
                    Local0 += One
                }

                TEM1 = Local0
            }
            Case (0x08)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.TP03
                If ((Local0 & 0x80))
                {
                    SIGN = One
                    Local0 ^= 0xFF
                    Local0 += One
                }

                TEM1 = Local0
            }
            Case (0x0F)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.TP06
                If ((Local0 & 0x80))
                {
                    SIGN = One
                    Local0 ^= 0xFF
                    Local0 += One
                }

                TEM1 = Local0
            }
            Case (0x0B)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.TP09
                If ((Local0 & 0x80))
                {
                    SIGN = One
                    Local0 ^= 0xFF
                    Local0 += One
                }

                TEM1 = Local0
            }
            Case (0x2B)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.TP04
                If ((Local0 & 0x80))
                {
                    SIGN = One
                    Local0 ^= 0xFF
                    Local0 += One
                }

                TEM1 = Local0
            }
            Case (0x0E)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTEM
                If ((0x0AAA > Local0))
                {
                    SIGN = One
                    Local0 = (0x0AAA - Local0)
                    Local0 /= 0x0A
                    Local0 ^= 0xFF
                    Local0 += One
                }
                Else
                {
                    Local0 -= 0x0AAA
                    Local0 /= 0x0A
                }

                TEM1 = Local0
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \GTMP.BUFF */
    }

    Method (STMT, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        Local0 = Arg0
        CreateByteField (BUFF, Zero, STAT)
        CreateWordField (Arg0, 0x02, SSNB)
        CreateByteField (Arg0, 0x04, SINU)
        CreateByteField (Arg0, 0x05, ULTT)
        CreateByteField (Arg0, 0x06, SINL)
        CreateByteField (Arg0, 0x07, LLTT)
        STAT = Zero
        If (((SINU > One) || (SINL > One)))
        {
            STAT = One
            Return (BUFF) /* \STMT.BUFF */
        }
        ElseIf ((SINU == SINL))
        {
            If ((SINU == One))
            {
                If ((ULTT > LLTT))
                {
                    STAT = One
                    Return (BUFF) /* \STMT.BUFF */
                }
            }
            ElseIf ((LLTT > ULTT))
            {
                STAT = One
                Return (BUFF) /* \STMT.BUFF */
            }
        }
        ElseIf ((SINU > SINL))
        {
            STAT = One
            Return (BUFF) /* \STMT.BUFF */
        }

        If ((SINU == Zero))
        {
            Local0 = ULTT /* \STMT.ULTT */
        }
        Else
        {
            Local0 = ULTT /* \STMT.ULTT */
            Local0 ^= 0xFF
            Local0 += One
        }

        If ((SINL == Zero))
        {
            Local1 = LLTT /* \STMT.LLTT */
        }
        Else
        {
            Local1 = LLTT /* \STMT.LLTT */
            Local1 ^= 0xFF
            Local1 += One
        }

        Switch (ToInteger (SSNB))
        {
            Case (Zero)
            {
                \_SB.PCI0.LPC0.EC0.WTER (0x0A50, Local0)
                \_SB.PCI0.LPC0.EC0.WTER (0x0A51, Local1)
                \_SB.PCI0.LPC0.EC0.CPOF = One
                \_SB.PCI0.LPC0.EC0.CPUF = One
            }
            Case (0x05)
            {
                \_SB.PCI0.LPC0.EC0.WTER (0x0A5A, Local0)
                \_SB.PCI0.LPC0.EC0.WTER (0x0A5B, Local1)
                \_SB.PCI0.LPC0.EC0.SCOF = One
                \_SB.PCI0.LPC0.EC0.SCUF = One
            }
            Case (0x0B)
            {
                \_SB.PCI0.LPC0.EC0.WTER (0x0A5E, Local0)
                \_SB.PCI0.LPC0.EC0.WTER (0x0A5F, Local1)
                \_SB.PCI0.LPC0.EC0.DROF = One
                \_SB.PCI0.LPC0.EC0.DRUF = One
            }
            Case (0x07)
            {
                \_SB.PCI0.LPC0.EC0.WTER (0x0A52, Local0)
                \_SB.PCI0.LPC0.EC0.WTER (0x0A53, Local1)
                \_SB.PCI0.LPC0.EC0.TCOF = One
                \_SB.PCI0.LPC0.EC0.TCUF = One
            }
            Case (0x08)
            {
                \_SB.PCI0.LPC0.EC0.WTER (0x0A56, Local0)
                \_SB.PCI0.LPC0.EC0.WTER (0x0A57, Local1)
                \_SB.PCI0.LPC0.EC0.CGOF = One
                \_SB.PCI0.LPC0.EC0.CGUF = One
            }
            Case (0x0F)
            {
                \_SB.PCI0.LPC0.EC0.WTER (0x0A4E, Local0)
                \_SB.PCI0.LPC0.EC0.WTER (0x0A4F, Local1)
                \_SB.PCI0.LPC0.EC0.AMOF = One
                \_SB.PCI0.LPC0.EC0.AMUF = One
            }
            Case (0x0E)
            {
                \_SB.PCI0.LPC0.EC0.WTER (0x0A4C, Local0)
                \_SB.PCI0.LPC0.EC0.WTER (0x0A4D, Local1)
                \_SB.PCI0.LPC0.EC0.BAOF = One
                \_SB.PCI0.LPC0.EC0.BAUF = One
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \STMT.BUFF */
    }

    Method (GPSI, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, CPSI)
        STAT = Zero
        CPSI = 0x04
        Return (BUFF) /* \GPSI.BUFF */
    }

    Method (GPCI, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, PWRV)
        CreateByteField (Arg0, 0x02, PWSN)
        STAT = Zero
        Switch (ToInteger (PWSN))
        {
            Case (0x02)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.RDER (0x0D28)
                Local1 = \_SB.PCI0.LPC0.EC0.RDER (0x0D27)
                Local0 <<= 0x08
                Local0 += Local1
                If ((Local0 & 0x8000))
                {
                    Local0 ^= 0xFFFF
                    Local0 += One
                }

                Local1 = \_SB.PCI0.LPC0.EC0.BTPV
                Local0 *= Local1
                Local0 /= 0x000F4240
                PWRV = Local0
            }
            Default
            {
                PWRV = Zero
                STAT = One
            }

        }

        Return (BUFF) /* \GPCI.BUFF */
    }

    Method (GLIV, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, ENLV)
        CreateByteField (BUFF, 0x02, KBLV)
        ENLV = One
        KBLV = \_SB.PCI0.LPC0.EC0.RDER (0x0ADA)
        STAT = Zero
        Return (BUFF) /* \GLIV.BUFF */
    }

    Method (GFNS, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (Arg0, 0x02, FANN)
        CreateByteField (BUFF, Zero, STAT)
        CreateWordField (BUFF, One, FANS)
        STAT = Zero
        FANS = Zero
        Switch (ToInteger (FANN))
        {
            Case (Zero)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0A00) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0A01) | Local1)
                FANS = Local2
            }
            Case (One)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0A02) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0A03) | Local1)
                FANS = Local2
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \GFNS.BUFF */
    }

    Method (GCVA, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (Arg0, 0x02, RNUM)
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, SIGN)
        CreateWordField (BUFF, 0x02, RNVA)
        STAT = Zero
        Switch (ToInteger (RNUM))
        {
            Case (Zero)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0111) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0112) | Local1)
                SIGN = Zero
                RNVA = Local2
                RNVA *= 0x32
            }
            Case (One)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0191) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0192) | Local1)
                SIGN = Zero
                RNVA = Local2
                RNVA *= 0x32
            }
            Case (0x10)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0113) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0114) | Local1)
                SIGN = Zero
                RNVA = Local2
                RNVA *= 0x0A
            }
            Case (0x11)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0193) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0194) | Local1)
                SIGN = Zero
                RNVA = Local2
                RNVA *= 0x0A
            }
            Case (0x20)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTPV
                SIGN = Zero
                RNVA = Local0
            }
            Case (0x30)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0D28) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0D27) | Local1)
                If ((Local2 & 0x8000))
                {
                    SIGN = One
                    Local2 ^= 0xFFFF
                    Local2 += One
                }
                Else
                {
                    SIGN = Zero
                }

                RNVA = Local2
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \GCVA.BUFF */
    }

    Method (STMP, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (Arg0, 0x02, SNUM)
        CreateByteField (Arg0, 0x03, SMOD)
        CreateByteField (Arg0, 0x04, SIGN)
        CreateByteField (Arg0, 0x05, TEM1)
        CreateByteField (Arg0, 0x06, TEM2)
        STAT = Zero
        If ((SMOD == Zero))
        {
            Return (BUFF) /* \STMP.BUFF */
        }

        If ((SIGN == Zero))
        {
            Local0 = TEM1 /* \STMP.TEM1 */
        }
        ElseIf ((SIGN == One))
        {
            Local0 = ((TEM1 - One) ^ 0xFF)
        }
        Else
        {
            STAT = One
            Return (BUFF) /* \STMP.BUFF */
        }

        Switch (ToInteger (SNUM))
        {
            Case (Zero)
            {
                \_SB.PCI0.LPC0.EC0.TP00 = Local0
            }
            Case (0x05)
            {
                \_SB.PCI0.LPC0.EC0.TP04 = Local0
            }
            Case (0x07)
            {
                \_SB.PCI0.LPC0.EC0.TP02 = Local0
            }
            Case (0x08)
            {
                \_SB.PCI0.LPC0.EC0.TP03 = Local0
            }
            Case (0x0B)
            {
                \_SB.PCI0.LPC0.EC0.TP09 = Local0
            }
            Case (0x0E)
            {
                Local0 <<= 0x08
                Local0 |= TEM2 /* \STMP.TEM2 */
                \_SB.PCI0.LPC0.EC0.BTEM = Local0
            }
            Case (0x0F)
            {
                \_SB.PCI0.LPC0.EC0.TP06 = Local0
            }
            Case (0x2B)
            {
                \_SB.PCI0.LPC0.EC0.TP04 = Local0
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \STMP.BUFF */
    }

    Method (GBAI, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (Arg0, 0x02, RNUM)
        CreateByteField (BUFF, Zero, STAT)
        CreateField (BUFF, 0x08, 0x10, INF1)
        CreateField (BUFF, 0x18, 0x10, INF2)
        CreateField (BUFF, 0x28, 0x70, INF3)
        CreateField (BUFF, 0x08, 0x08, INF4)
        CreateField (BUFF, 0x10, 0x08, INF5)
        CreateField (BUFF, 0x18, 0x08, INF6)
        CreateField (BUFF, 0x20, 0x08, INF7)
        STAT = Zero
        Switch (ToInteger (RNUM))
        {
            Case (Zero)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BRSO
                INF1 = Local0
            }
            Case (One)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTCC
                INF1 = Local0
            }
            Case (0x02)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTCV
                INF1 = Local0
            }
            Case (0x03)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTRV
                INF1 = Local0
            }
            Case (0x04)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.MFDT
                INF1 = Local0
            }
            Case (0x05)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTSN
                INF1 = Local0
            }
            Case (0x06)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.DNON
                INF1 = Local0
                Local0 = \_SB.PCI0.LPC0.EC0.DNTW
                INF2 = Local0
                Local0 = \_SB.PCI0.LPC0.EC0.DNTH
                INF3 = Local0
            }
            Case (0x07)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0DD7) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0DD6) | Local1)
                INF1 = Local2
            }
            Case (0x08)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0DD5) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0DD4) | Local1)
                INF1 = Local2
            }
            Case (0x09)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0DD3) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0DD2) | Local1)
                INF1 = Local2
            }
            Case (0x0A)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0DD1) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0DD0) | Local1)
                INF1 = Local2
            }
            Case (0x0B)
            {
                INF4 = \_SB.PCI0.LPC0.EC0.RDER (0x049E)
                INF5 = \_SB.PCI0.LPC0.EC0.RDER (0x049F)
            }
            Case (0x0C)
            {
                INF4 = \_SB.PCI0.LPC0.EC0.RDER (0x04A0)
                INF5 = \_SB.PCI0.LPC0.EC0.RDER (0x04A1)
                INF6 = \_SB.PCI0.LPC0.EC0.RDER (0x04A2)
                INF7 = \_SB.PCI0.LPC0.EC0.RDER (0x04A3)
            }
            Case (0x0D)
            {
                INF4 = \_SB.PCI0.LPC0.EC0.RDER (0x04A4)
                INF5 = \_SB.PCI0.LPC0.EC0.RDER (0x04A5)
                INF6 = \_SB.PCI0.LPC0.EC0.RDER (0x04A6)
                INF7 = \_SB.PCI0.LPC0.EC0.RDER (0x04A7)
            }
            Case (0x0E)
            {
                INF4 = \_SB.PCI0.LPC0.EC0.RDER (0x0ACA)
                INF5 = \_SB.PCI0.LPC0.EC0.RDER (0x0ACB)
                INF6 = \_SB.PCI0.LPC0.EC0.RDER (0x0ACC)
                INF7 = \_SB.PCI0.LPC0.EC0.RDER (0x0ACD)
            }
            Case (0x0F)
            {
                INF4 = \_SB.PCI0.LPC0.EC0.RDER (0x04A8)
                INF5 = \_SB.PCI0.LPC0.EC0.RDER (0x04A9)
                INF6 = \_SB.PCI0.LPC0.EC0.RDER (0x04AA)
                INF7 = \_SB.PCI0.LPC0.EC0.RDER (0x04AB)
            }
            Case (0x15)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTEM
                INF1 = Local0
            }
            Case (0x16)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BCCT
                INF1 = Local0
            }
            Case (0x17)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTRC
                INF1 = Local0
            }
            Case (0x18)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BRSO
                INF1 = Local0
            }
            Case (0x19)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BTPV
                INF1 = Local0
            }
            Case (0x1A)
            {
                Local0 = \_SB.PCI0.LPC0.EC0.BFCC
                INF1 = Local0
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \GBAI.BUFF */
    }

    Method (GCII, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (Arg0, 0x02, RNUM)
        CreateByteField (BUFF, Zero, STAT)
        CreateWordField (BUFF, One, CICI)
        STAT = Zero
        Switch (ToInteger (RNUM))
        {
            Case (Zero)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0D9D) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0D9C) | Local1)
                CICI = Local2
            }
            Case (One)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0D9B) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0D9A) | Local1)
                CICI = Local2
            }
            Case (0x04)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x02A1) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x02A0) | Local1)
                CICI = Local2
            }
            Case (0x05)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x02B5) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x02B4) | Local1)
                CICI = Local2
            }
            Case (0x06)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x047B) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x047A) | Local1)
                CICI = Local2
            }
            Case (0x07)
            {
                Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x02A3) << 0x08)
                Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x02A2) | Local1)
                CICI = Local2
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \GCII.BUFF */
    }

    Method (GADI, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GADI.BUFF */
    }

    Method (GTPS, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, PDST)
        STAT = Zero
        Local0 = \_SB.PCI0.LPC0.EC0.PDEN
        PDST = Local0
        Return (BUFF) /* \GTPS.BUFF */
    }

    Method (STPS, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (Arg0, 0x02, STPS)
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        Switch (ToInteger (STPS))
        {
            Case (One)
            {
                \_SB.PCI0.LPC0.EC0.EC66 = 0x80
                Sleep (0x64)
                \_SB.PCI0.LPC0.EC0.EC62 = 0x10
                Sleep (0x64)
                Local0 = \_SB.PCI0.LPC0.EC0.EC62
                Local1 = (Local0 | 0x04)
                \_SB.PCI0.LPC0.EC0.EC66 = 0x81
                Sleep (0x64)
                \_SB.PCI0.LPC0.EC0.EC62 = 0x10
                Sleep (0x64)
                \_SB.PCI0.LPC0.EC0.EC62 = Local1
                STAT = Zero
            }
            Case (Zero)
            {
                \_SB.PCI0.LPC0.EC0.EC66 = 0x80
                Sleep (0x64)
                \_SB.PCI0.LPC0.EC0.EC62 = 0x10
                Sleep (0x64)
                Local0 = \_SB.PCI0.LPC0.EC0.EC62
                Local1 = (Local0 & 0xFB)
                \_SB.PCI0.LPC0.EC0.EC66 = 0x81
                Sleep (0x64)
                \_SB.PCI0.LPC0.EC0.EC62 = 0x10
                Sleep (0x64)
                \_SB.PCI0.LPC0.EC0.EC62 = Local1
                STAT = Zero
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \STPS.BUFF */
    }

    Method (GRCS, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (GCPL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GCPL.BUFF */
    }

    Method (SPLV, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SPLV.BUFF */
    }

    Method (GODP, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GODP.BUFF */
    }

    Method (SODP, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SODP.BUFF */
    }

    Method (SBTT, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (Arg0, 0x02, TCPV)
        CreateByteField (Arg0, 0x03, PCPV)
        STAT = Zero
        If (((PCPV <= 0x64) && (TCPV >= Zero)))
        {
            \_SB.PCI0.LPC0.EC0.ECCC (0x82, TCPV, PCPV, Zero)
        }
        Else
        {
            STAT = One
        }

        Return (BUFF) /* \SBTT.BUFF */
    }

    Method (GBTT, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, TCPV)
        CreateByteField (BUFF, 0x02, PCPV)
        STAT = Zero
        TCPV = \_SB.PCI0.LPC0.EC0.STCP
        PCPV = \_SB.PCI0.LPC0.EC0.SPCP
        Return (BUFF) /* \GBTT.BUFF */
    }

    Method (SBAD, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (Arg0, 0x02, SBDS)
        STAT = Zero
        Switch (ToInteger (SBDS))
        {
            Case (One)
            {
                \_SB.PCI0.LPC0.EC0.E25D = 0xD4
                Sleep (0x64)
                \_SB.PCI0.LPC0.EC0.E25C = 0x1A
            }
            Case (0x02)
            {
                \_SB.PCI0.LPC0.EC0.E25D = 0xD4
                Sleep (0x64)
                \_SB.PCI0.LPC0.EC0.E25C = 0x1B
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \SBAD.BUFF */
    }

    Method (GBAD, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, RBDS)
        STAT = Zero
        Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0D20) >> 0x06)
        Switch (Local1)
        {
            Case (Zero)
            {
                RBDS = 0x02
            }
            Case (One)
            {
                RBDS = One
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \GBAD.BUFF */
    }

    Method (GAIT, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateWordField (BUFF, One, ACIT)
        STAT = Zero
        Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x04CC) << 0x08)
        Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x04CD) | Local1)
        ACIT = Local2
        Return (BUFF) /* \GAIT.BUFF */
    }

    Method (SBCM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SBCM.BUFF */
    }

    Method (GBCM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GBCM.BUFF */
    }

    Method (GFRS, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, FKRS)
        STAT = Zero
        If (\_SB.PCI0.LPC0.EC0.FNST)
        {
            FKRS = One
        }
        Else
        {
            FKRS = 0x02
        }

        Return (BUFF) /* \GFRS.BUFF */
    }

    Method (SFRS, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (Arg0, 0x02, FKRR)
        STAT = Zero
        Switch (ToInteger (FKRR))
        {
            Case (0x02)
            {
                \_SB.PCI0.LPC0.EC0.ECCC (0x46, 0xA1, Zero, Zero)
            }
            Case (One)
            {
                \_SB.PCI0.LPC0.EC0.ECCC (0x46, 0xA0, Zero, Zero)
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \SFRS.BUFF */
    }

    Method (SMLS, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (Arg0, 0x02, SMSR)
        STAT = Zero
        Switch (ToInteger (SMSR))
        {
            Case (Zero)
            {
                \_SB.PCI0.LPC0.EC0.ECCC (0x48, 0xA1, Zero, Zero)
            }
            Case (One)
            {
                \_SB.PCI0.LPC0.EC0.ECCC (0x48, 0xA0, Zero, Zero)
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \SMLS.BUFF */
    }

    Method (GFNM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GFNM.BUFF */
    }

    Method (SFNM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SFNM.BUFF */
    }

    Method (GTUB, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        Local0 = Arg0
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, MODE)
        STAT = Zero
        DAIN = Local0
        MODE = \_SB.PCI0.LPC0.EC0.ECRD (RefOf (\_SB.PCI0.LPC0.EC0.TUBF))
        DAOU = BUFF /* \GTUB.BUFF */
        Return (BUFF) /* \GTUB.BUFF */
    }

    Method (STUB, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        Local0 = Arg0
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        DAIN = Local0
        Name (INPT, Buffer (0x40){})
        INPT = DAIN /* External reference */
        If (((DerefOf (INPT [0x02]) != Zero) & (
            DerefOf (INPT [0x02]) != One)))
        {
            STAT = One
        }
        ElseIf ((DerefOf (INPT [0x02]) == Zero))
        {
            \_SB.PCI0.LPC0.EC0.ECWT (Zero, RefOf (\_SB.PCI0.LPC0.EC0.TUBF))
        }
        Else
        {
            \_SB.PCI0.LPC0.EC0.ECWT (One, RefOf (\_SB.PCI0.LPC0.EC0.TUBF))
        }

        Return (BUFF) /* \STUB.BUFF */
    }

    Method (GWKM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GWKM.BUFF */
    }

    Method (SWKM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SWKM.BUFF */
    }

    Method (GPFM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GPFM.BUFF */
    }

    Method (SPFM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SPFM.BUFF */
    }

    Method (SFNS, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SFNS.BUFF */
    }

    Method (WWST, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (Arg0, 0x02, VA1B)
        CreateByteField (Arg0, 0x03, VA2B)
        CreateByteField (Arg0, 0x04, VA3B)
        CreateByteField (Arg0, 0x05, VA4B)
        CreateByteField (Arg0, 0x06, VC1H)
        CreateByteField (Arg0, 0x07, VC2H)
        CreateByteField (Arg0, 0x08, VC3H)
        CreateByteField (Arg0, 0x09, VC4H)
        CreateByteField (Arg0, 0x0A, VC1T)
        CreateByteField (Arg0, 0x0B, VC2T)
        CreateByteField (Arg0, 0x0C, VC3T)
        CreateByteField (Arg0, 0x0D, VC4T)
        CreateByteField (Arg0, 0x0E, VC1L)
        CreateByteField (Arg0, 0x0F, VC2L)
        CreateByteField (Arg0, 0x10, VC3L)
        CreateByteField (Arg0, 0x11, VC4L)
        CreateByteField (Arg0, 0x12, VC1R)
        CreateByteField (Arg0, 0x13, VC2R)
        CreateByteField (Arg0, 0x14, VC3R)
        CreateByteField (Arg0, 0x15, VC4R)
        CreateByteField (Arg0, 0x16, VK1H)
        CreateByteField (Arg0, 0x17, VK2H)
        CreateByteField (Arg0, 0x18, VK3H)
        CreateByteField (Arg0, 0x19, VK4H)
        CreateByteField (Arg0, 0x1A, VK1T)
        CreateByteField (Arg0, 0x1B, VK2T)
        CreateByteField (Arg0, 0x1C, VK3T)
        CreateByteField (Arg0, 0x1D, VK4T)
        CreateByteField (Arg0, 0x1E, VD1T)
        CreateByteField (Arg0, 0x1F, VD2T)
        CreateByteField (Arg0, 0x20, VD3T)
        CreateByteField (Arg0, 0x21, VD4T)
        CreateByteField (Arg0, 0x22, VL1P)
        CreateByteField (Arg0, 0x23, VL2P)
        CreateByteField (Arg0, 0x24, VL3P)
        CreateByteField (Arg0, 0x25, VL4P)
        CreateByteField (Arg0, 0x26, VR1P)
        CreateByteField (Arg0, 0x27, VR2P)
        CreateByteField (Arg0, 0x28, VR3P)
        CreateByteField (Arg0, 0x29, VR4P)
        CreateByteField (Arg0, 0x2A, VT1D)
        CreateByteField (Arg0, 0x2B, VT2D)
        CreateByteField (Arg0, 0x2C, VT3D)
        CreateByteField (Arg0, 0x2D, VT4D)
        CreateByteField (Arg0, 0x2E, VD1D)
        CreateByteField (Arg0, 0x2F, VD2D)
        CreateByteField (Arg0, 0x30, VD3D)
        CreateByteField (Arg0, 0x31, VD4D)
        CreateByteField (Arg0, 0x32, VA1D)
        CreateByteField (Arg0, 0x33, VA2D)
        CreateByteField (Arg0, 0x34, VA3D)
        CreateByteField (Arg0, 0x35, VA4D)
        \_SB.PCI0.LPC0.EC0.WTER (0x9100, VA1B)
        \_SB.PCI0.LPC0.EC0.WTER (0x9101, VA2B)
        \_SB.PCI0.LPC0.EC0.WTER (0x9102, VA3B)
        \_SB.PCI0.LPC0.EC0.WTER (0x9103, VA4B)
        \_SB.PCI0.LPC0.EC0.WTER (0x9104, VC1H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9105, VC2H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9106, VC3H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9107, VC4H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9104, VC1H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9105, VC2H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9106, VC3H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9107, VC4H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9108, VC1T)
        \_SB.PCI0.LPC0.EC0.WTER (0x9109, VC2T)
        \_SB.PCI0.LPC0.EC0.WTER (0x910A, VC3T)
        \_SB.PCI0.LPC0.EC0.WTER (0x910B, VC4T)
        \_SB.PCI0.LPC0.EC0.WTER (0x910C, VC1L)
        \_SB.PCI0.LPC0.EC0.WTER (0x910D, VC2L)
        \_SB.PCI0.LPC0.EC0.WTER (0x910E, VC3L)
        \_SB.PCI0.LPC0.EC0.WTER (0x910F, VC4L)
        \_SB.PCI0.LPC0.EC0.WTER (0x9110, VC1R)
        \_SB.PCI0.LPC0.EC0.WTER (0x9111, VC2R)
        \_SB.PCI0.LPC0.EC0.WTER (0x9112, VC3R)
        \_SB.PCI0.LPC0.EC0.WTER (0x9113, VC4R)
        \_SB.PCI0.LPC0.EC0.WTER (0x9114, VK1H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9115, VK2H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9116, VK3H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9117, VK4H)
        \_SB.PCI0.LPC0.EC0.WTER (0x9118, VK1T)
        \_SB.PCI0.LPC0.EC0.WTER (0x9119, VK2T)
        \_SB.PCI0.LPC0.EC0.WTER (0x911A, VK3T)
        \_SB.PCI0.LPC0.EC0.WTER (0x911B, VK4T)
        \_SB.PCI0.LPC0.EC0.WTER (0x911C, VD1T)
        \_SB.PCI0.LPC0.EC0.WTER (0x911D, VD2T)
        \_SB.PCI0.LPC0.EC0.WTER (0x911E, VD3T)
        \_SB.PCI0.LPC0.EC0.WTER (0x911F, VD4T)
        \_SB.PCI0.LPC0.EC0.WTER (0x9120, VL1P)
        \_SB.PCI0.LPC0.EC0.WTER (0x9121, VL2P)
        \_SB.PCI0.LPC0.EC0.WTER (0x9122, VL3P)
        \_SB.PCI0.LPC0.EC0.WTER (0x9123, VL4P)
        \_SB.PCI0.LPC0.EC0.WTER (0x9124, VR1P)
        \_SB.PCI0.LPC0.EC0.WTER (0x9125, VR2P)
        \_SB.PCI0.LPC0.EC0.WTER (0x9126, VR3P)
        \_SB.PCI0.LPC0.EC0.WTER (0x9127, VR4P)
        \_SB.PCI0.LPC0.EC0.WTER (0x9128, VT1D)
        \_SB.PCI0.LPC0.EC0.WTER (0x9129, VT2D)
        \_SB.PCI0.LPC0.EC0.WTER (0x912A, VT3D)
        \_SB.PCI0.LPC0.EC0.WTER (0x912B, VT4D)
        \_SB.PCI0.LPC0.EC0.WTER (0x912C, VD1D)
        \_SB.PCI0.LPC0.EC0.WTER (0x912D, VD2D)
        \_SB.PCI0.LPC0.EC0.WTER (0x912E, VD3D)
        \_SB.PCI0.LPC0.EC0.WTER (0x912F, VD4D)
        \_SB.PCI0.LPC0.EC0.WTER (0x9130, VA1D)
        \_SB.PCI0.LPC0.EC0.WTER (0x9131, VA2D)
        \_SB.PCI0.LPC0.EC0.WTER (0x9132, VA3D)
        \_SB.PCI0.LPC0.EC0.WTER (0x9133, VA4D)
        Return (BUFF) /* \WWST.BUFF */
    }

    Method (GVNT, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, CPUD)
        CreateByteField (BUFF, 0x02, DGPU)
        CreateByteField (BUFF, 0x03, SOCN)
        CreateByteField (BUFF, 0x04, GPUN)
        CreateByteField (BUFF, 0x05, TYPC)
        CreateByteField (BUFF, 0x06, CHAN)
        CreateByteField (BUFF, 0x07, DDRN)
        CreateByteField (BUFF, 0x08, GDDR)
        CreateByteField (BUFF, 0x09, AMBN)
        CreateByteField (BUFF, 0x0A, CPVN)
        CreateByteField (BUFF, 0x0B, GPVN)
        CreateByteField (BUFF, 0x0C, OPTN)
        Local0 = \_SB.PCI0.LPC0.EC0.TP00
        CPUD = Local0
        DGPU = Zero
        Local0 = \_SB.PCI0.LPC0.EC0.TP08
        SOCN = Local0
        GPUN = Zero
        Local0 = \_SB.PCI0.LPC0.EC0.TP02
        TYPC = Local0
        Local0 = \_SB.PCI0.LPC0.EC0.TP03
        CHAN = Local0
        Local0 = \_SB.PCI0.LPC0.EC0.TP09
        DDRN = Local0
        GDDR = Zero
        Local0 = \_SB.PCI0.LPC0.EC0.TP06
        AMBN = Local0
        Local0 = \_SB.PCI0.LPC0.EC0.TP04
        CPVN = Local0
        GPVN = Zero
        OPTN = Zero
        Return (BUFF) /* \GVNT.BUFF */
    }

    Method (GSTP, 1, Serialized)
    {
        Local0 = Arg0
        CreateByteField (Local0, 0x02, ITCD)
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, MGOU)
        STAT = Zero
        Switch (ITCD)
        {
            Case (Zero)
            {
                MGOU = MGSB /* \MGSB */
            }
            Case (0x10)
            {
                MGOU = MGTT /* \MGTT */
            }
            Case (0x20)
            {
                MGOU = MGUP /* \MGUP */
            }
            Case (0x21)
            {
                MGOU = MGHD /* \MGHD */
            }
            Case (0x22)
            {
                MGOU = MGPD /* \MGPD */
            }
            Case (0x23)
            {
                MGOU = MGCA /* \MGCA */
            }
            Case (0x24)
            {
                MGOU = MGAU /* \MGAU */
            }
            Case (0x25)
            {
                MGOU = MGWF /* \MGWF */
            }
            Case (0x26)
            {
                MGOU = MGBT /* \MGBT */
            }
            Case (0x27)
            {
                MGOU = MGFP /* \MGFP */
            }
            Case (0x28)
            {
                STAT = One
                MGOU = Zero
            }
            Case (0x29)
            {
                STAT = One
                MGOU = Zero
            }
            Case (0x2B)
            {
                STAT = One
                MGOU = Zero
            }
            Case (0x2C)
            {
                MGOU = MGVT /* \MGVT */
            }
            Case (0x2D)
            {
                STAT = One
                MGOU = Zero
            }
            Case (0x30)
            {
                MGOU = MGKB /* \MGKB */
            }
            Case (0x31)
            {
                MGOU = MGLP /* \MGLP */
            }
            Case (0x40)
            {
                STAT = One
                MGOU = Zero
            }
            Case (0x41)
            {
                MGOU = MGDP /* \MGDP */
            }
            Case (0x42)
            {
                If ((ToInteger (MGWW) == 0xFE))
                {
                    STAT = One
                }
                Else
                {
                    MGOU = MGWW /* \MGWW */
                }
            }
            Case (0x50)
            {
                If ((ToInteger (MGEM) == 0x24))
                {
                    MGOU = Zero
                }

                If ((ToInteger (MGEM) == 0x18))
                {
                    MGOU = One
                }

                If ((ToInteger (MGEM) == 0x12))
                {
                    MGOU = 0x02
                }

                If ((ToInteger (MGEM) == 0x06))
                {
                    MGOU = 0x03
                }

                If ((ToInteger (MGEM) == 0x09))
                {
                    MGOU = 0x04
                }

                If ((ToInteger (MGEM) == 0x21))
                {
                    MGOU = 0x05
                }
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \GSTP.BUFF */
    }

    Method (SSTP, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (SLGO, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (GLGO, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (SLOG, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SLOG.BUFF */
    }

    Method (RCM1, 1, Serialized)
    {
        OperationRegion (CMOS, SystemIO, 0x72, 0x02)
        Field (CMOS, AnyAcc, NoLock, Preserve)
        {
            HIND,   8, 
            HDAT,   8
        }

        HIND = Arg0
        Local0 = HDAT /* \RCM1.HDAT */
        Return (Local0)
    }

    Method (GLOG, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        Name (POST, Buffer (0x82)
        {
            /* 0000 */  0x20, 0x29, 0x28, 0x25, 0x2B, 0x2A, 0x2D, 0x2C,  //  )(%+*-,
            /* 0008 */  0x31, 0x11, 0x2E, 0x2F, 0x3A, 0x3E, 0x4F, 0x53,  // 1../:>OS
            /* 0010 */  0x49, 0x46, 0x35, 0x45, 0x36, 0x37, 0x41, 0x3F,  // IF5E67A?
            /* 0018 */  0x3B, 0x3C, 0x38, 0x39, 0x47, 0x58, 0x44, 0x48,  // ;<89GXDH
            /* 0020 */  0x51, 0x50, 0x42, 0x5B, 0x69, 0x29, 0xB0, 0xB1,  // QPB[i)..
            /* 0028 */  0xB2, 0xB3, 0xB4, 0xB5, 0xB6, 0xB7, 0x76, 0x00,  // ......v.
            /* 0030 */  0x7F, 0x00, 0x0F, 0x00, 0x1B, 0x1C, 0x1D, 0x1E,  // ........
            /* 0038 */  0x21, 0x22, 0x23, 0x24, 0x27, 0x43, 0x26, 0x71,  // !"#$'C&q
            /* 0040 */  0x61, 0x5A, 0x5D, 0x5E, 0x72, 0x5C, 0x55, 0x00,  // aZ]^r\U.
            /* 0048 */  0x00, 0x7F, 0x09, 0x83, 0x00, 0x7F, 0x04, 0x24,  // .......$
            /* 0050 */  0x41, 0x52, 0x4D, 0xA2, 0x59, 0x10, 0x11, 0x12,  // ARM.Y...
            /* 0058 */  0x13, 0x15, 0x16, 0x20, 0x17, 0x18, 0x26, 0x28,  // ... ..&(
            /* 0060 */  0x1D, 0x27, 0x2B, 0x3C, 0x2E, 0x05, 0x25, 0x30,  // .'+<..%0
            /* 0068 */  0xFB, 0xF4, 0xE4, 0xA4, 0x94, 0x55, 0x95, 0xA7,  // .....U..
            /* 0070 */  0xA6, 0xF3, 0xF4, 0xF5, 0xDC, 0xD0, 0x29, 0x1B,  // ......).
            /* 0078 */  0x61, 0x41, 0x06, 0xA5, 0xC8, 0xC7, 0x21, 0x2A,  // aA....!*
            /* 0080 */  0x02, 0x54                                       // .T
        })
        Name (POSH, Buffer (0x82)
        {
            /* 0000 */  0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD,  // ........
            /* 0008 */  0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD,  // ........
            /* 0010 */  0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD,  // ........
            /* 0018 */  0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD,  // ........
            /* 0020 */  0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0x00, 0x00, 0x00,  // ........
            /* 0028 */  0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xD5,  // ........
            /* 0030 */  0xD5, 0x0C, 0x0C, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD,  // ........
            /* 0038 */  0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD,  // ........
            /* 0040 */  0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0xDD, 0x00, 0x96,  // ........
            /* 0048 */  0x95, 0x95, 0x0C, 0x00, 0x75, 0x75, 0x0E, 0x0E,  // ....uu..
            /* 0050 */  0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,  // ........
            /* 0058 */  0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,  // ........
            /* 0060 */  0x00, 0x00, 0x00, 0x00, 0x00, 0x0E, 0x0E, 0x00,  // ........
            /* 0068 */  0x00, 0x10, 0x10, 0x00, 0x10, 0x10, 0x10, 0x00,  // ........
            /* 0070 */  0x00, 0x10, 0x10, 0x10, 0x10, 0x10, 0x00, 0x00,  // ........
            /* 0078 */  0x00, 0x00, 0x0E, 0x00, 0x10, 0x10, 0x10, 0x10,  // ........
            /* 0080 */  0xFC, 0x10                                       // ..
        })
        Name (SHUT, Buffer (0x27)
        {
            /* 0000 */  0x01, 0x02, 0x03, 0x05, 0x06, 0x07, 0x0B, 0x0C,  // ........
            /* 0008 */  0x0E, 0x0F, 0x13, 0x15, 0x16, 0x31, 0x34, 0x35,  // .....145
            /* 0010 */  0x39, 0x3A, 0x3B, 0x3E, 0x3F, 0x40, 0x41, 0x42,  // 9:;>?@AB
            /* 0018 */  0x43, 0x44, 0x47, 0x48, 0x51, 0x52, 0xC3, 0xC4,  // CDGHQR..
            /* 0020 */  0xC5, 0xC6, 0xC7, 0xD6, 0xEC, 0xFD, 0xFE         // .......
        })
        Name (WAKE, Buffer (0x15)
        {
            /* 0000 */  0x01, 0x02, 0x03, 0x04, 0x05, 0x07, 0x20, 0x21,  // ...... !
            /* 0008 */  0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x40, 0x42,  // #$%&'(@B
            /* 0010 */  0x44, 0xD0, 0xFC, 0xFD, 0xFE                     // D....
        })
        CreateByteField (BUFF, Zero, OUT0)
        CreateByteField (BUFF, One, OUT1)
        CreateByteField (BUFF, 0x02, OUT2)
        CreateByteField (BUFF, 0x03, OUT3)
        CreateByteField (BUFF, 0x04, OUT4)
        CreateByteField (BUFF, 0x05, OUT5)
        CreateByteField (BUFF, 0x06, OUT6)
        CreateByteField (BUFF, 0x07, OUT7)
        CreateByteField (BUFF, 0x08, OUT8)
        CreateByteField (BUFF, 0x09, OUT9)
        CreateByteField (BUFF, 0x0A, OU10)
        CreateByteField (BUFF, 0x0B, OU11)
        CreateByteField (BUFF, 0x0C, OU12)
        CreateByteField (BUFF, 0x0D, OU13)
        CreateByteField (BUFF, 0x0E, OU14)
        CreateByteField (BUFF, 0x0F, OU15)
        CreateByteField (BUFF, 0x10, OU16)
        CreateByteField (BUFF, 0x11, OU17)
        CreateByteField (BUFF, 0x12, OU18)
        CreateByteField (BUFF, 0x13, OU19)
        CreateByteField (BUFF, 0x14, OU20)
        CreateByteField (BUFF, 0x15, OU21)
        CreateByteField (BUFF, 0x16, OU22)
        OUT0 = Zero
        OUT1 = 0xB0
        OUT2 = RCM1 (0x6F)
        OUT3 = 0xB1
        OUT4 = 0xEE
        Local0 = Zero
        OUT5 = RCM1 (0xF0)
        OUT6 = RCM1 (0xF1)
        While ((Local0 < 0x82))
        {
            Local1 = DerefOf (POST [Local0])
            Local2 = DerefOf (POSH [Local0])
            If ((OUT6 == Local2))
            {
                If ((OUT5 == Local1))
                {
                    OUT4 = 0xCC
                    Break
                }
            }

            Local0 += One
        }

        OUT7 = RCM1 (0xF2)
        OUT8 = RCM1 (0xF3)
        OUT9 = RCM1 (0xF7)
        OU10 = RCM1 (0xF6)
        OU11 = RCM1 (0xF5)
        OU12 = RCM1 (0xF4)
        OU13 = 0xB1
        OU14 = 0xEE
        Local0 = Zero
        OU15 = RCM1 (0xF8)
        OU16 = RCM1 (0xF9)
        While ((Local0 < 0x82))
        {
            Local1 = DerefOf (POST [Local0])
            Local2 = DerefOf (POSH [Local0])
            If ((OU16 == Local2))
            {
                If ((OU15 == Local1))
                {
                    OU14 = 0xCC
                    Break
                }
            }

            Local0 += One
        }

        OU17 = RCM1 (0xFA)
        OU18 = RCM1 (0xFB)
        OU19 = RCM1 (0xFF)
        OU20 = RCM1 (0xFE)
        OU21 = RCM1 (0xFD)
        OU22 = RCM1 (0xFC)
        BUFF [0x17] = 0xE0
        BUFF [0x18] = 0xEE
        Local0 = Zero
        BUFF [0x19] = \_SB.PCI0.LPC0.EC0.RDER (0x0591)
        Local2 = \_SB.PCI0.LPC0.EC0.RDER (0x0591)
        While ((Local0 < 0x27))
        {
            Local1 = DerefOf (SHUT [Local0])
            If ((Local2 == Local1))
            {
                BUFF [0x18] = 0xCC
                Break
            }

            Local0 += One
        }

        BUFF [0x1A] = Zero
        BUFF [0x1B] = \_SB.PCI0.LPC0.EC0.BRSO
        BUFF [0x1C] = \_SB.PCI0.LPC0.EC0.RDER (0x0594)
        BUFF [0x1D] = \_SB.PCI0.LPC0.EC0.RDER (0x0595)
        BUFF [0x1E] = \_SB.PCI0.LPC0.EC0.RDER (0x0596)
        BUFF [0x1F] = \_SB.PCI0.LPC0.EC0.RDER (0x0597)
        BUFF [0x20] = 0xE0
        BUFF [0x21] = 0xEE
        Local0 = Zero
        BUFF [0x22] = \_SB.PCI0.LPC0.EC0.RDER (0x0599)
        Local2 = \_SB.PCI0.LPC0.EC0.RDER (0x0599)
        While ((Local0 < 0x27))
        {
            Local1 = DerefOf (SHUT [Local0])
            If ((Local2 == Local1))
            {
                BUFF [0x21] = 0xCC
                Break
            }

            Local0 += One
        }

        BUFF [0x23] = Zero
        BUFF [0x24] = \_SB.PCI0.LPC0.EC0.BRSO
        BUFF [0x25] = \_SB.PCI0.LPC0.EC0.RDER (0x059C)
        BUFF [0x26] = \_SB.PCI0.LPC0.EC0.RDER (0x059D)
        BUFF [0x27] = \_SB.PCI0.LPC0.EC0.RDER (0x059E)
        BUFF [0x28] = \_SB.PCI0.LPC0.EC0.RDER (0x059F)
        BUFF [0x29] = 0xE0
        BUFF [0x2A] = 0xEE
        Local0 = Zero
        BUFF [0x2B] = \_SB.PCI0.LPC0.EC0.RDER (0x05A1)
        Local2 = \_SB.PCI0.LPC0.EC0.RDER (0x05A1)
        While ((Local0 < 0x27))
        {
            Local1 = DerefOf (SHUT [Local0])
            If ((Local2 == Local1))
            {
                BUFF [0x2A] = 0xCC
                Break
            }

            Local0 += One
        }

        BUFF [0x2C] = Zero
        BUFF [0x2D] = \_SB.PCI0.LPC0.EC0.BRSO
        BUFF [0x2E] = \_SB.PCI0.LPC0.EC0.RDER (0x05A4)
        BUFF [0x2F] = \_SB.PCI0.LPC0.EC0.RDER (0x05A5)
        BUFF [0x30] = \_SB.PCI0.LPC0.EC0.RDER (0x05A6)
        BUFF [0x31] = \_SB.PCI0.LPC0.EC0.RDER (0x05A7)
        BUFF [0x32] = 0xE0
        BUFF [0x33] = 0xEE
        Local0 = Zero
        BUFF [0x34] = \_SB.PCI0.LPC0.EC0.RDER (0x05A9)
        Local2 = \_SB.PCI0.LPC0.EC0.RDER (0x05A9)
        While ((Local0 < 0x27))
        {
            Local1 = DerefOf (SHUT [Local0])
            If ((Local2 == Local1))
            {
                BUFF [0x33] = 0xCC
                Break
            }

            Local0 += One
        }

        BUFF [0x35] = Zero
        BUFF [0x36] = \_SB.PCI0.LPC0.EC0.BRSO
        BUFF [0x37] = \_SB.PCI0.LPC0.EC0.RDER (0x05AC)
        BUFF [0x38] = \_SB.PCI0.LPC0.EC0.RDER (0x05AD)
        BUFF [0x39] = \_SB.PCI0.LPC0.EC0.RDER (0x05AE)
        BUFF [0x3A] = \_SB.PCI0.LPC0.EC0.RDER (0x05AF)
        BUFF [0x3B] = 0xE1
        BUFF [0x3C] = 0xEE
        Local0 = Zero
        BUFF [0x3D] = \_SB.PCI0.LPC0.EC0.RDER (0x05B1)
        Local2 = \_SB.PCI0.LPC0.EC0.RDER (0x05B1)
        While ((Local0 < 0x15))
        {
            Local1 = DerefOf (WAKE [Local0])
            If ((Local2 == Local1))
            {
                BUFF [0x3C] = 0xCC
                Break
            }

            Local0 += One
        }

        BUFF [0x3E] = Zero
        BUFF [0x3F] = \_SB.PCI0.LPC0.EC0.BRSO
        BUFF [0x40] = \_SB.PCI0.LPC0.EC0.RDER (0x05B4)
        BUFF [0x41] = \_SB.PCI0.LPC0.EC0.RDER (0x05B5)
        BUFF [0x42] = \_SB.PCI0.LPC0.EC0.RDER (0x05B6)
        BUFF [0x43] = \_SB.PCI0.LPC0.EC0.RDER (0x05B7)
        BUFF [0x44] = 0xE1
        BUFF [0x45] = 0xEE
        Local0 = Zero
        BUFF [0x46] = \_SB.PCI0.LPC0.EC0.RDER (0x05B9)
        Local2 = \_SB.PCI0.LPC0.EC0.RDER (0x05B9)
        While ((Local0 < 0x15))
        {
            Local1 = DerefOf (WAKE [Local0])
            If ((Local2 == Local1))
            {
                BUFF [0x45] = 0xCC
                Break
            }

            Local0 += One
        }

        BUFF [0x47] = Zero
        BUFF [0x48] = \_SB.PCI0.LPC0.EC0.BRSO
        BUFF [0x49] = \_SB.PCI0.LPC0.EC0.RDER (0x05BC)
        BUFF [0x4A] = \_SB.PCI0.LPC0.EC0.RDER (0x05BD)
        BUFF [0x4B] = \_SB.PCI0.LPC0.EC0.RDER (0x05BE)
        BUFF [0x4C] = \_SB.PCI0.LPC0.EC0.RDER (0x05BF)
        BUFF [0x4D] = 0xE1
        BUFF [0x4E] = 0xEE
        Local0 = Zero
        BUFF [0x4F] = \_SB.PCI0.LPC0.EC0.RDER (0x05C1)
        Local2 = \_SB.PCI0.LPC0.EC0.RDER (0x05C1)
        While ((Local0 < 0x15))
        {
            Local1 = DerefOf (WAKE [Local0])
            If ((Local2 == Local1))
            {
                BUFF [0x4E] = 0xCC
                Break
            }

            Local0 += One
        }

        BUFF [0x50] = Zero
        BUFF [0x51] = \_SB.PCI0.LPC0.EC0.BRSO
        BUFF [0x52] = \_SB.PCI0.LPC0.EC0.RDER (0x05C4)
        BUFF [0x53] = \_SB.PCI0.LPC0.EC0.RDER (0x05C5)
        BUFF [0x54] = \_SB.PCI0.LPC0.EC0.RDER (0x05C6)
        BUFF [0x55] = \_SB.PCI0.LPC0.EC0.RDER (0x05C7)
        BUFF [0x56] = 0xE1
        BUFF [0x57] = 0xEE
        Local0 = Zero
        BUFF [0x58] = \_SB.PCI0.LPC0.EC0.RDER (0x05C9)
        Local2 = \_SB.PCI0.LPC0.EC0.RDER (0x05C9)
        While ((Local0 < 0x15))
        {
            Local1 = DerefOf (WAKE [Local0])
            If ((Local2 == Local1))
            {
                BUFF [0x57] = 0xCC
                Break
            }

            Local0 += One
        }

        BUFF [0x59] = Zero
        BUFF [0x5A] = \_SB.PCI0.LPC0.EC0.BRSO
        BUFF [0x5B] = \_SB.PCI0.LPC0.EC0.RDER (0x05CC)
        BUFF [0x5C] = \_SB.PCI0.LPC0.EC0.RDER (0x05CD)
        BUFF [0x5D] = \_SB.PCI0.LPC0.EC0.RDER (0x05CE)
        BUFF [0x5E] = \_SB.PCI0.LPC0.EC0.RDER (0x05CF)
        Return (BUFF) /* \GLOG.BUFF */
    }

    Method (SLED, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SLED.BUFF */
    }

    Method (GLED, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GLED.BUFF */
    }

    Method (GNTB, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (SNTB, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (SSWL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SSWL.BUFF */
    }

    Method (GSWL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        Local0 = Arg0
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        DAIN = Local0
        HSMI ()
        BUFF = DAOU /* External reference */
        Return (BUFF) /* \GSWL.BUFF */
    }

    Method (SECL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SECL.BUFF */
    }

    Method (GECL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GECL.BUFF */
    }

    Method (SPDV, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SPDV.BUFF */
    }

    Method (GPDV, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateWordField (BUFF, One, PDVS)
        CreateByteField (BUFF, 0x03, PDSZ)
        STAT = Zero
        Local1 = (\_SB.PCI0.LPC0.EC0.RDER (0x0101) << 0x08)
        Local2 = (\_SB.PCI0.LPC0.EC0.RDER (0x0100) | Local1)
        PDVS = Local2
        PDSZ = 0x80
        Return (BUFF) /* \GPDV.BUFF */
    }

    Method (SOSF, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (GOSF, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (SKBT, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        Local0 = Arg0
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        DAIN = Local0
        HSMI ()
        BUFF = DAOU /* External reference */
        Return (BUFF) /* \SKBT.BUFF */
    }

    Method (GKBT, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, One, KBTL)
        CreateByteField (BUFF, 0x02, KBTH)
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        KBTL = \_SB.PCI0.LPC0.EC0.KLLB
        KBTH = \_SB.PCI0.LPC0.EC0.KLHB
        Return (BUFF) /* \GKBT.BUFF */
    }

    Method (GKBM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, MODE)
        STAT = Zero
        MODE = \_SB.PCI0.LPC0.EC0.ECRD (RefOf (\_SB.PCI0.LPC0.EC0.KBMF))
        Return (BUFF) /* \GKBM.BUFF */
    }

    Method (SKBM, 1, Serialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (Arg0, 0x02, SKBM)
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        Switch (ToInteger (SKBM))
        {
            Case (Zero)
            {
                \_SB.PCI0.LPC0.EC0.ECWT (Zero, RefOf (\_SB.PCI0.LPC0.EC0.KBMF))
            }
            Case (One)
            {
                \_SB.PCI0.LPC0.EC0.ECWT (One, RefOf (\_SB.PCI0.LPC0.EC0.KBMF))
            }
            Case (0x02)
            {
                \_SB.PCI0.LPC0.EC0.ECWT (0x02, RefOf (\_SB.PCI0.LPC0.EC0.KBMF))
            }
            Case (0x03)
            {
                \_SB.PCI0.LPC0.EC0.ECWT (0x03, RefOf (\_SB.PCI0.LPC0.EC0.KBMF))
            }
            Case (0x04)
            {
                \_SB.PCI0.LPC0.EC0.ECWT (0x04, RefOf (\_SB.PCI0.LPC0.EC0.KBMF))
            }
            Case (0x10)
            {
                \_SB.PCI0.LPC0.EC0.ECWT (0x10, RefOf (\_SB.PCI0.LPC0.EC0.KBMF))
            }
            Default
            {
                STAT = One
            }

        }

        Return (BUFF) /* \SKBM.BUFF */
    }

    Method (SKBL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (Arg0, 0x02, SKAL)
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        If (((ToInteger (SKAL) <= 0xFF) & (ToInteger (SKAL
            ) >= Zero)))
        {
            \_SB.PCI0.LPC0.EC0.ECWT (ToInteger (SKAL), RefOf (\_SB.PCI0.LPC0.EC0.KBLF))
        }
        Else
        {
            STAT = One
        }

        Return (BUFF) /* \SKBL.BUFF */
    }

    Method (GECV, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \GECV.BUFF */
    }

    Method (SECV, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \SECV.BUFF */
    }

    Method (GBAF, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        CreateByteField (BUFF, One, ACDU)
        CreateByteField (BUFF, 0x02, DCZE)
        ACDU = \_SB.PCI0.LPC0.EC0.ABD3
        DCZE = \_SB.PCI0.LPC0.EC0.BDT0
        Return (BUFF) /* \GBAF.BUFF */
    }

    Method (GEPH, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, ECPS)
        CreateByteField (BUFF, 0x02, PHC1)
        CreateByteField (BUFF, 0x03, PHC2)
        PHC1 = \_SB.PCI0.LPC0.EC0.PHCC
        PHC2 = \_SB.PCI0.LPC0.EC0.PHCT
        If (((PHC1 == One) || (PHC2 == One)))
        {
            ECPS = One
        }
        Else
        {
            ECPS = Zero
        }

        STAT = Zero
        Return (BUFF) /* \GEPH.BUFF */
    }

    Method (GBTM, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, BOT1)
        CreateByteField (BUFF, 0x02, BOT2)
        CreateByteField (BUFF, 0x03, SINA)
        OperationRegion (SMAA, SystemMemory, 0xFE0B0990, 0x80)
        Field (SMAA, ByteAcc, Lock, Preserve)
        {
            CMDB,   8, 
            Offset (0x02), 
            Offset (0x03), 
            DAT0,   8, 
            DAT1,   8
        }

        SINA = Acquire (\_SB.PCI0.LPC0.EC0.QEVT, 0x07D0)
        If ((SINA == Zero))
        {
            CMDB = 0x84
            Sleep (0x64)
            If ((CMDB == Zero))
            {
                SINA = Zero
            }
            Else
            {
                SINA = One
            }

            Release (\_SB.PCI0.LPC0.EC0.QEVT)
            BOT1 = DAT0 /* \GBTM.DAT0 */
            BOT2 = DAT1 /* \GBTM.DAT1 */
            STAT = SINA /* \GBTM.SINA */
            SINA = Zero
        }
        Else
        {
            Release (\_SB.PCI0.LPC0.EC0.QEVT)
            STAT = One
        }

        Return (BUFF) /* \GBTM.BUFF */
    }

    Method (HADS, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \HADS.BUFF */
    }

    Method (WCM1, 2, Serialized)
    {
        OperationRegion (CMOS, SystemIO, 0x72, 0x02)
        Field (CMOS, AnyAcc, NoLock, Preserve)
        {
            HIND,   8, 
            HDAT,   8
        }

        HIND = Arg0
        HDAT = Arg1
    }

    Method (SPLO, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        CreateWordField (Arg0, 0x02, WLS0)
        If ((WLS0 == Zero))
        {
            \_SB.PCI0.LPC0.EC0.LOPO = One
        }

        If ((WLS0 == One))
        {
            \_SB.PCI0.LPC0.EC0.LOPO = Zero
        }

        If ((WLS0 == Zero))
        {
            WCM1 (0x90, 0xAA)
        }

        If ((WLS0 == One))
        {
            WCM1 (0x90, 0xBB)
        }

        Return (BUFF) /* \SPLO.BUFF */
    }

    Method (GPLO, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, LPOS)
        STAT = Zero
        If ((\_SB.PCI0.LPC0.EC0.LOPO == Zero))
        {
            LPOS = One
        }

        If ((\_SB.PCI0.LPC0.EC0.LOPO == One))
        {
            LPOS = Zero
        }

        Return (BUFF) /* \GPLO.BUFF */
    }

    Method (GFCC, 1, NotSerialized)
    {
        DAIN = Arg0
        HSMI ()
        Return (DAOU) /* External reference */
    }

    Method (GKEY, 1, NotSerialized)
    {
        DIN2 = Arg0
        HSMI ()
        Return (DOU2) /* External reference */
    }

    Method (WKEY, 1, NotSerialized)
    {
        DIN2 = Arg0
        HSMI ()
        Return (DOU2) /* External reference */
    }

    Method (GLCF, 1, NotSerialized)
    {
        DIN2 = Arg0
        HSMI ()
        Return (DOU2) /* External reference */
    }

    Method (WLCF, 1, NotSerialized)
    {
        DIN2 = Arg0
        HSMI ()
        Return (DOU2) /* External reference */
    }

    Method (ISIA, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        CreateByteField (BUFF, One, VTRB)
        STAT = Zero
        CreateByteField (Arg0, 0x02, ISBT)
        VTRB = ISBT /* \ISIA.ISBT */
        \_SB.PCI0.LPC0.EC0.STNU = VTRB /* \ISIA.VTRB */
        Return (BUFF) /* \ISIA.BUFF */
    }

    Method (GAPL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        CreateByteField (BUFF, One, PDDL)
        CreateDWordField (BUFF, 0x04, WPD0)
        CreateDWordField (BUFF, 0x08, WPD1)
        CreateDWordField (BUFF, 0x0C, WPD2)
        CreateDWordField (BUFF, 0x10, WPD3)
        CreateDWordField (BUFF, 0x14, WPD4)
        CreateByteField (BUFF, 0x18, WPD5)
        CreateByteField (BUFF, 0x1A, WPD6)
        CreateByteField (BUFF, 0x1C, WPD7)
        CreateByteField (BUFF, 0x1E, WPD8)
        CreateByteField (BUFF, 0x20, WPD9)
        CreateByteField (BUFF, 0x22, WP10)
        CreateByteField (BUFF, 0x24, WP11)
        CreateByteField (BUFF, 0x26, WP12)
        CreateByteField (BUFF, 0x28, WP13)
        CreateByteField (BUFF, 0x2A, WP14)
        CreateByteField (BUFF, 0x2C, WP15)
        CreateByteField (BUFF, 0x2E, WP16)
        CreateByteField (BUFF, 0x30, WP17)
        CreateByteField (BUFF, 0x32, WP18)
        CreateByteField (BUFF, 0x34, WP19)
        CreateByteField (BUFF, 0x36, WP20)
        CreateByteField (BUFF, 0x38, WP21)
        CreateByteField (BUFF, 0x39, WP22)
        CreateByteField (BUFF, 0x3A, WP23)
        CreateByteField (Arg0, 0x02, PDDS)
        If ((PDDS == One))
        {
            PDDL = Zero
            WPD0 = \_SB.PCI0.LPC0.EC0.EPD0
            WPD1 = \_SB.PCI0.LPC0.EC0.EPD1
            WPD2 = \_SB.PCI0.LPC0.EC0.EPD2
            WPD3 = \_SB.PCI0.LPC0.EC0.EPD3
            WPD4 = \_SB.PCI0.LPC0.EC0.EPD4
            WPD5 = \_SB.PCI0.LPC0.EC0.EPD5
            WPD6 = \_SB.PCI0.LPC0.EC0.EPD6
            WPD7 = \_SB.PCI0.LPC0.EC0.EPD7
            WPD8 = \_SB.PCI0.LPC0.EC0.EPD8
            WPD9 = \_SB.PCI0.LPC0.EC0.EPD9
            WP10 = \_SB.PCI0.LPC0.EC0.EP10
            WP11 = \_SB.PCI0.LPC0.EC0.EP11
            WP12 = \_SB.PCI0.LPC0.EC0.EP12
            WP13 = \_SB.PCI0.LPC0.EC0.EP13
            WP14 = \_SB.PCI0.LPC0.EC0.EP14
            WP15 = \_SB.PCI0.LPC0.EC0.EP15
            WP16 = \_SB.PCI0.LPC0.EC0.EP16
            WP17 = \_SB.PCI0.LPC0.EC0.EP17
            WP18 = \_SB.PCI0.LPC0.EC0.EP18
            WP19 = \_SB.PCI0.LPC0.EC0.EP19
            WP20 = \_SB.PCI0.LPC0.EC0.EP20
            WP21 = \_SB.PCI0.LPC0.EC0.EP21
            WP22 = \_SB.PCI0.LPC0.EC0.EP22
            WP23 = \_SB.PCI0.LPC0.EC0.EP23
        }

        If ((PDDS == 0x02))
        {
            PDDL = \_SB.PCI0.LPC0.EC0.QDDL
            WPD0 = \_SB.PCI0.LPC0.EC0.QPD0
            WPD1 = \_SB.PCI0.LPC0.EC0.QPD1
            WPD2 = \_SB.PCI0.LPC0.EC0.QPD2
            WPD3 = \_SB.PCI0.LPC0.EC0.QPD3
            WPD4 = \_SB.PCI0.LPC0.EC0.QPD4
            WPD5 = \_SB.PCI0.LPC0.EC0.QPD5
            WPD6 = \_SB.PCI0.LPC0.EC0.QPD6
            WPD7 = \_SB.PCI0.LPC0.EC0.QPD7
            WPD8 = \_SB.PCI0.LPC0.EC0.QPD8
            WPD9 = \_SB.PCI0.LPC0.EC0.QPD9
            WP10 = \_SB.PCI0.LPC0.EC0.QP10
            WP11 = \_SB.PCI0.LPC0.EC0.QP11
            WP12 = \_SB.PCI0.LPC0.EC0.QP12
            WP13 = \_SB.PCI0.LPC0.EC0.QP13
            WP14 = \_SB.PCI0.LPC0.EC0.QP14
            WP15 = \_SB.PCI0.LPC0.EC0.QP15
            WP16 = \_SB.PCI0.LPC0.EC0.QP16
            WP17 = \_SB.PCI0.LPC0.EC0.QP17
            WP18 = \_SB.PCI0.LPC0.EC0.QP18
            WP19 = \_SB.PCI0.LPC0.EC0.QP19
            WP20 = \_SB.PCI0.LPC0.EC0.QP20
            WP21 = \_SB.PCI0.LPC0.EC0.QP21
            WP22 = \_SB.PCI0.LPC0.EC0.QP22
            WP23 = \_SB.PCI0.LPC0.EC0.QP23
        }

        If ((PDDS == 0x03))
        {
            PDDL = Zero
            WPD0 = \_SB.PCI0.LPC0.EC0.YPD0
            WPD1 = \_SB.PCI0.LPC0.EC0.YPD1
            WPD2 = \_SB.PCI0.LPC0.EC0.YPD2
            WPD3 = \_SB.PCI0.LPC0.EC0.YPD3
            WPD4 = \_SB.PCI0.LPC0.EC0.YPD4
            WPD5 = \_SB.PCI0.LPC0.EC0.YPD5
            WPD6 = \_SB.PCI0.LPC0.EC0.YPD6
            WPD7 = \_SB.PCI0.LPC0.EC0.YPD7
            WPD8 = \_SB.PCI0.LPC0.EC0.YPD8
            WPD9 = \_SB.PCI0.LPC0.EC0.YPD9
            WP10 = \_SB.PCI0.LPC0.EC0.YP10
            WP11 = \_SB.PCI0.LPC0.EC0.YP11
            WP12 = \_SB.PCI0.LPC0.EC0.YP12
            WP13 = \_SB.PCI0.LPC0.EC0.YP13
            WP14 = \_SB.PCI0.LPC0.EC0.YP14
            WP15 = \_SB.PCI0.LPC0.EC0.YP15
            WP16 = \_SB.PCI0.LPC0.EC0.YP16
            WP17 = \_SB.PCI0.LPC0.EC0.YP17
            WP18 = \_SB.PCI0.LPC0.EC0.YP18
            WP19 = \_SB.PCI0.LPC0.EC0.YP19
            WP20 = \_SB.PCI0.LPC0.EC0.YP20
            WP21 = \_SB.PCI0.LPC0.EC0.YP21
            WP22 = \_SB.PCI0.LPC0.EC0.YP22
            WP23 = \_SB.PCI0.LPC0.EC0.YP23
        }

        Return (BUFF) /* \GAPL.BUFF */
    }

    Method (STPD, 2, Serialized)
    {
        If ((DPTC == One))
        {
            Name (DSPL, Buffer (0x07){})
            CreateWordField (DSPL, Zero, SSZE)
            CreateByteField (DSPL, 0x02, PMDA)
            CreateDWordField (DSPL, 0x03, PMDB)
            SSZE = 0x07
            PMDA = Arg0
            PMDB = Arg1
            \_SB.ALIB (0x0C, DSPL)
        }
    }

    Method (SAPL, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = Zero
        CreateByteField (Arg0, 0x02, PDDL)
        CreateByteField (Arg0, 0x03, PDDT)
        CreateDWordField (Arg0, 0x04, WPD0)
        CreateDWordField (Arg0, 0x08, WPD1)
        CreateDWordField (Arg0, 0x0C, WPD2)
        CreateDWordField (Arg0, 0x10, WPD3)
        CreateDWordField (Arg0, 0x14, WPD4)
        CreateByteField (Arg0, 0x18, WPD5)
        CreateByteField (Arg0, 0x1A, WPD6)
        CreateByteField (Arg0, 0x1C, WPD7)
        CreateByteField (Arg0, 0x1E, WPD8)
        CreateByteField (Arg0, 0x20, WPD9)
        CreateByteField (Arg0, 0x22, WP10)
        CreateByteField (Arg0, 0x24, WP11)
        CreateByteField (Arg0, 0x26, WP12)
        CreateByteField (Arg0, 0x28, WP13)
        CreateByteField (Arg0, 0x2A, WP14)
        CreateByteField (Arg0, 0x2C, WP15)
        CreateByteField (Arg0, 0x2E, WP16)
        CreateByteField (Arg0, 0x30, WP17)
        CreateByteField (Arg0, 0x32, WP18)
        CreateByteField (Arg0, 0x34, WP19)
        CreateByteField (Arg0, 0x36, WP20)
        CreateByteField (Arg0, 0x38, WP21)
        CreateByteField (Arg0, 0x39, WP22)
        CreateByteField (Arg0, 0x3A, WP23)
        \_SB.PCI0.LPC0.EC0.QDDL = PDDL /* \SAPL.PDDL */
        \_SB.PCI0.LPC0.EC0.QDDT = PDDT /* \SAPL.PDDT */
        \_SB.PCI0.LPC0.EC0.QPD0 = WPD0 /* \SAPL.WPD0 */
        \_SB.PCI0.LPC0.EC0.QPD1 = WPD1 /* \SAPL.WPD1 */
        \_SB.PCI0.LPC0.EC0.QPD2 = WPD2 /* \SAPL.WPD2 */
        \_SB.PCI0.LPC0.EC0.QPD3 = WPD3 /* \SAPL.WPD3 */
        \_SB.PCI0.LPC0.EC0.QPD4 = WPD4 /* \SAPL.WPD4 */
        \_SB.PCI0.LPC0.EC0.QPD5 = WPD5 /* \SAPL.WPD5 */
        \_SB.PCI0.LPC0.EC0.QPD6 = WPD6 /* \SAPL.WPD6 */
        \_SB.PCI0.LPC0.EC0.QPD7 = WPD7 /* \SAPL.WPD7 */
        \_SB.PCI0.LPC0.EC0.QPD8 = WPD8 /* \SAPL.WPD8 */
        \_SB.PCI0.LPC0.EC0.QPD9 = WPD9 /* \SAPL.WPD9 */
        \_SB.PCI0.LPC0.EC0.QP10 = WP10 /* \SAPL.WP10 */
        \_SB.PCI0.LPC0.EC0.QP11 = WP11 /* \SAPL.WP11 */
        \_SB.PCI0.LPC0.EC0.QP12 = WP12 /* \SAPL.WP12 */
        \_SB.PCI0.LPC0.EC0.QP13 = WP13 /* \SAPL.WP13 */
        \_SB.PCI0.LPC0.EC0.QP14 = WP14 /* \SAPL.WP14 */
        \_SB.PCI0.LPC0.EC0.QP15 = WP15 /* \SAPL.WP15 */
        \_SB.PCI0.LPC0.EC0.QP16 = WP16 /* \SAPL.WP16 */
        \_SB.PCI0.LPC0.EC0.QP17 = WP17 /* \SAPL.WP17 */
        \_SB.PCI0.LPC0.EC0.QP18 = WP18 /* \SAPL.WP18 */
        \_SB.PCI0.LPC0.EC0.QP19 = WP19 /* \SAPL.WP19 */
        \_SB.PCI0.LPC0.EC0.QP20 = WP20 /* \SAPL.WP20 */
        \_SB.PCI0.LPC0.EC0.QP21 = WP21 /* \SAPL.WP21 */
        \_SB.PCI0.LPC0.EC0.QP22 = WP22 /* \SAPL.WP22 */
        \_SB.PCI0.LPC0.EC0.QP23 = WP23 /* \SAPL.WP23 */
        If ((PDDL == One))
        {
            If (!Acquire (\_SB.PCI0.LPC0.EC0.ASM0, 0x012C))
            {
                If ((\_SB.PCI0.LPC0.EC0.EPD0 != Zero))
                {
                    STPD (0x06, \_SB.PCI0.LPC0.EC0.EPD0)
                    \_SB.PCI0.LPC0.EC0.YPD0 = \_SB.PCI0.LPC0.EC0.EPD0
                }

                If ((\_SB.PCI0.LPC0.EC0.EPD1 != Zero))
                {
                    STPD (0x07, \_SB.PCI0.LPC0.EC0.EPD1)
                    \_SB.PCI0.LPC0.EC0.YPD1 = \_SB.PCI0.LPC0.EC0.EPD1
                }

                If ((\_SB.PCI0.LPC0.EC0.EPD3 != Zero))
                {
                    STPD (0x05, \_SB.PCI0.LPC0.EC0.EPD3)
                    \_SB.PCI0.LPC0.EC0.YPD3 = \_SB.PCI0.LPC0.EC0.EPD3
                }

                If ((\_SB.PCI0.LPC0.EC0.EPD4 != Zero))
                {
                    STPD (0x2E, \_SB.PCI0.LPC0.EC0.EPD4)
                    \_SB.PCI0.LPC0.EC0.YPD4 = \_SB.PCI0.LPC0.EC0.EPD4
                }

                If ((\_SB.PCI0.LPC0.EC0.EPD5 != Zero))
                {
                    STPD (0x22, \_SB.PCI0.LPC0.EC0.EPD5)
                    \_SB.PCI0.LPC0.EC0.YPD5 = \_SB.PCI0.LPC0.EC0.EPD5
                }

                If ((\_SB.PCI0.LPC0.EC0.EPD7 != Zero))
                {
                    STPD (0x26, \_SB.PCI0.LPC0.EC0.EPD7)
                    \_SB.PCI0.LPC0.EC0.YPD7 = \_SB.PCI0.LPC0.EC0.EPD7
                }

                If ((\_SB.PCI0.LPC0.EC0.EPD8 != Zero))
                {
                    STPD (0x27, \_SB.PCI0.LPC0.EC0.EPD8)
                    \_SB.PCI0.LPC0.EC0.YPD8 = \_SB.PCI0.LPC0.EC0.EPD8
                }

                If ((\_SB.PCI0.LPC0.EC0.EP13 != Zero))
                {
                    STPD (0x2C, \_SB.PCI0.LPC0.EC0.EP13)
                    \_SB.PCI0.LPC0.EC0.YP13 = \_SB.PCI0.LPC0.EC0.EP13
                }

                If ((\_SB.PCI0.LPC0.EC0.EP15 != Zero))
                {
                    STPD (0x20, \_SB.PCI0.LPC0.EC0.EP15)
                    \_SB.PCI0.LPC0.EC0.YP15 = \_SB.PCI0.LPC0.EC0.EP15
                }

                If ((\_SB.PCI0.LPC0.EC0.EP17 != Zero))
                {
                    STPD (0x24, \_SB.PCI0.LPC0.EC0.EP17)
                    \_SB.PCI0.LPC0.EC0.YP17 = \_SB.PCI0.LPC0.EC0.EP17
                }

                If ((\_SB.PCI0.LPC0.EC0.EP18 != Zero))
                {
                    STPD (0x25, \_SB.PCI0.LPC0.EC0.EP18)
                    \_SB.PCI0.LPC0.EC0.YP18 = \_SB.PCI0.LPC0.EC0.EP18
                }

                Release (\_SB.PCI0.LPC0.EC0.ASM0)
            }
        }

        If ((PDDL == 0x02))
        {
            If (!Acquire (\_SB.PCI0.LPC0.EC0.ASM0, 0x012C))
            {
                If ((PDDT == One))
                {
                    If ((WPD0 != Zero))
                    {
                        If (((WPD0 < \_SB.PCI0.LPC0.EC0.EPD0) || (\_SB.PCI0.LPC0.EC0.EPD0 == Zero)))
                        {
                            STPD (0x06, WPD0)
                            \_SB.PCI0.LPC0.EC0.YPD0 = WPD0 /* \SAPL.WPD0 */
                        }
                        Else
                        {
                            STPD (0x06, \_SB.PCI0.LPC0.EC0.EPD0)
                            \_SB.PCI0.LPC0.EC0.YPD0 = \_SB.PCI0.LPC0.EC0.EPD0
                        }
                    }

                    If ((WPD1 != Zero))
                    {
                        If (((WPD1 < \_SB.PCI0.LPC0.EC0.EPD1) || (\_SB.PCI0.LPC0.EC0.EPD1 == Zero)))
                        {
                            STPD (0x07, WPD1)
                            \_SB.PCI0.LPC0.EC0.YPD1 = WPD1 /* \SAPL.WPD1 */
                        }
                        Else
                        {
                            STPD (0x07, \_SB.PCI0.LPC0.EC0.EPD1)
                            \_SB.PCI0.LPC0.EC0.YPD1 = \_SB.PCI0.LPC0.EC0.EPD1
                        }
                    }

                    If ((WPD2 != Zero))
                    {
                        STPD (0x13, WPD2)
                        \_SB.PCI0.LPC0.EC0.YPD2 = WPD2 /* \SAPL.WPD2 */
                    }

                    If ((WPD3 != Zero))
                    {
                        If (((WPD3 < \_SB.PCI0.LPC0.EC0.EPD3) || (\_SB.PCI0.LPC0.EC0.EPD3 == Zero)))
                        {
                            STPD (0x05, WPD3)
                            \_SB.PCI0.LPC0.EC0.YPD3 = WPD3 /* \SAPL.WPD3 */
                        }
                        Else
                        {
                            STPD (0x05, \_SB.PCI0.LPC0.EC0.EPD3)
                            \_SB.PCI0.LPC0.EC0.YPD3 = \_SB.PCI0.LPC0.EC0.EPD3
                        }
                    }

                    If ((WPD4 != Zero))
                    {
                        If (((WPD4 < \_SB.PCI0.LPC0.EC0.EPD4) || (\_SB.PCI0.LPC0.EC0.EPD4 == Zero)))
                        {
                            STPD (0x2E, WPD4)
                            \_SB.PCI0.LPC0.EC0.YPD4 = WPD4 /* \SAPL.WPD4 */
                        }
                        Else
                        {
                            STPD (0x2E, \_SB.PCI0.LPC0.EC0.EPD4)
                            \_SB.PCI0.LPC0.EC0.YPD4 = \_SB.PCI0.LPC0.EC0.EPD4
                        }
                    }

                    If ((WPD5 != Zero))
                    {
                        If (((WPD5 < \_SB.PCI0.LPC0.EC0.EPD5) || (\_SB.PCI0.LPC0.EC0.EPD5 == Zero)))
                        {
                            STPD (0x22, WPD5)
                            \_SB.PCI0.LPC0.EC0.YPD5 = WPD5 /* \SAPL.WPD5 */
                        }
                        Else
                        {
                            STPD (0x22, \_SB.PCI0.LPC0.EC0.EPD5)
                            \_SB.PCI0.LPC0.EC0.YPD5 = \_SB.PCI0.LPC0.EC0.EPD5
                        }
                    }

                    If ((WPD6 != Zero))
                    {
                        STPD (0x23, WPD6)
                        \_SB.PCI0.LPC0.EC0.YPD6 = WPD6 /* \SAPL.WPD6 */
                    }
                }

                If ((PDDT == 0x02))
                {
                    If ((WPD7 != Zero))
                    {
                        If (((WPD7 < \_SB.PCI0.LPC0.EC0.EPD7) || (\_SB.PCI0.LPC0.EC0.EPD7 == Zero)))
                        {
                            STPD (0x26, WPD7)
                            \_SB.PCI0.LPC0.EC0.YPD7 = WPD7 /* \SAPL.WPD7 */
                        }
                        Else
                        {
                            STPD (0x26, \_SB.PCI0.LPC0.EC0.EPD7)
                            \_SB.PCI0.LPC0.EC0.YPD7 = \_SB.PCI0.LPC0.EC0.EPD7
                        }
                    }

                    If ((WPD8 != Zero))
                    {
                        If (((WPD8 < \_SB.PCI0.LPC0.EC0.EPD8) || (\_SB.PCI0.LPC0.EC0.EPD8 == Zero)))
                        {
                            STPD (0x27, WPD8)
                            \_SB.PCI0.LPC0.EC0.YPD8 = WPD8 /* \SAPL.WPD8 */
                        }
                        Else
                        {
                            STPD (0x27, \_SB.PCI0.LPC0.EC0.EPD8)
                            \_SB.PCI0.LPC0.EC0.YPD8 = \_SB.PCI0.LPC0.EC0.EPD8
                        }
                    }

                    If ((WPD9 != Zero))
                    {
                        STPD (0x28, WPD9)
                        \_SB.PCI0.LPC0.EC0.YPD9 = WPD9 /* \SAPL.WPD9 */
                    }

                    If ((WP10 != Zero))
                    {
                        STPD (0x29, WP10)
                        \_SB.PCI0.LPC0.EC0.YP10 = WP10 /* \SAPL.WP10 */
                    }

                    If ((WP11 != Zero))
                    {
                        STPD (0x2A, WP11)
                        \_SB.PCI0.LPC0.EC0.YP11 = WP11 /* \SAPL.WP11 */
                    }

                    If ((WP12 != Zero))
                    {
                        STPD (0x2B, WP12)
                        \_SB.PCI0.LPC0.EC0.YP12 = WP12 /* \SAPL.WP12 */
                    }

                    If ((WP13 != Zero))
                    {
                        If (((WP13 < \_SB.PCI0.LPC0.EC0.EP13) || (\_SB.PCI0.LPC0.EC0.EP13 == Zero)))
                        {
                            STPD (0x2C, WP13)
                            \_SB.PCI0.LPC0.EC0.YP13 = WP13 /* \SAPL.WP13 */
                        }
                        Else
                        {
                            STPD (0x2C, \_SB.PCI0.LPC0.EC0.EP13)
                            \_SB.PCI0.LPC0.EC0.YP13 = \_SB.PCI0.LPC0.EC0.EP13
                        }
                    }

                    If ((WP14 != Zero))
                    {
                        STPD (0x2D, WP14)
                        \_SB.PCI0.LPC0.EC0.YP14 = WP14 /* \SAPL.WP14 */
                    }

                    If ((WP15 != Zero))
                    {
                        If (((WP15 < \_SB.PCI0.LPC0.EC0.EP15) || (\_SB.PCI0.LPC0.EC0.EP15 == Zero)))
                        {
                            STPD (0x20, WP15)
                            \_SB.PCI0.LPC0.EC0.YP15 = WP15 /* \SAPL.WP15 */
                        }
                        Else
                        {
                            STPD (0x20, \_SB.PCI0.LPC0.EC0.EP15)
                            \_SB.PCI0.LPC0.EC0.YP15 = \_SB.PCI0.LPC0.EC0.EP15
                        }
                    }

                    If ((WP16 != Zero))
                    {
                        STPD (0x21, WP16)
                        \_SB.PCI0.LPC0.EC0.YP16 = WP16 /* \SAPL.WP16 */
                    }

                    If ((WP17 != Zero))
                    {
                        If (((WP17 < \_SB.PCI0.LPC0.EC0.EP17) || (\_SB.PCI0.LPC0.EC0.EP17 == Zero)))
                        {
                            STPD (0x24, WP17)
                            \_SB.PCI0.LPC0.EC0.YP17 = WP17 /* \SAPL.WP17 */
                        }
                        Else
                        {
                            STPD (0x24, \_SB.PCI0.LPC0.EC0.EP17)
                            \_SB.PCI0.LPC0.EC0.YP17 = \_SB.PCI0.LPC0.EC0.EP17
                        }
                    }

                    If ((WP18 != Zero))
                    {
                        If (((WP18 < \_SB.PCI0.LPC0.EC0.EP18) || (\_SB.PCI0.LPC0.EC0.EP18 == Zero)))
                        {
                            STPD (0x25, WP18)
                            \_SB.PCI0.LPC0.EC0.YP18 = WP18 /* \SAPL.WP18 */
                        }
                        Else
                        {
                            STPD (0x25, \_SB.PCI0.LPC0.EC0.EP18)
                            \_SB.PCI0.LPC0.EC0.YP18 = \_SB.PCI0.LPC0.EC0.EP18
                        }
                    }
                }

                Release (\_SB.PCI0.LPC0.EC0.ASM0)
            }
        }

        Return (BUFF) /* \SAPL.BUFF */
    }

    Method (IFCI, 1, NotSerialized)
    {
        Name (BUFF, Buffer (0x0100){})
        CreateByteField (BUFF, Zero, STAT)
        STAT = One
        Return (BUFF) /* \IFCI.BUFF */
    }

    OperationRegion (DBG0, SystemIO, 0x80, One)
    Field (DBG0, ByteAcc, NoLock, Preserve)
    {
        IO80,   8
    }

    OperationRegion (DBG1, SystemIO, 0x80, 0x02)
    Field (DBG1, WordAcc, NoLock, Preserve)
    {
        P80H,   16
    }

    OperationRegion (ACMS, SystemIO, 0x72, 0x02)
    Field (ACMS, ByteAcc, NoLock, Preserve)
    {
        ACMX,   8, 
        ACMA,   8
    }

    IndexField (ACMX, ACMA, ByteAcc, NoLock, Preserve)
    {
        Offset (0xB9), 
        IMEN,   8
    }

    OperationRegion (PSMI, SystemIO, 0xB0, 0x02)
    Field (PSMI, ByteAcc, NoLock, Preserve)
    {
        APMC,   8, 
        APMD,   8
    }

    OperationRegion (PMRG, SystemIO, 0x0CD6, 0x02)
    Field (PMRG, ByteAcc, NoLock, Preserve)
    {
        PMRI,   8, 
        PMRD,   8
    }

    IndexField (PMRI, PMRD, ByteAcc, NoLock, Preserve)
    {
            ,   6, 
        HPEN,   1, 
        Offset (0x60), 
        P1EB,   16, 
        Offset (0xF0), 
            ,   3, 
        RSTU,   1
    }

    OperationRegion (GSMG, SystemMemory, 0xFED81500, 0x03FF)
    Field (GSMG, AnyAcc, NoLock, Preserve)
    {
        Offset (0x5C), 
        Offset (0x5E), 
        GS23,   1, 
            ,   5, 
        GV23,   1, 
        GE23,   1, 
        Offset (0xA0), 
        Offset (0xA2), 
        GS40,   1, 
            ,   5, 
        GV40,   1, 
        GE40,   1
    }

    OperationRegion (GSMM, SystemMemory, 0xFED80000, 0x1000)
    Field (GSMM, AnyAcc, NoLock, Preserve)
    {
        Offset (0x288), 
            ,   1, 
        CLPS,   1, 
        Offset (0x2B0), 
            ,   2, 
        SLPS,   2, 
        Offset (0x3BB), 
            ,   6, 
        PWDE,   1
    }

    OperationRegion (P1E0, SystemIO, P1EB, 0x04)
    Field (P1E0, ByteAcc, NoLock, Preserve)
    {
            ,   14, 
        PEWS,   1, 
        WSTA,   1, 
            ,   14, 
        PEWD,   1
    }

    OperationRegion (IOCC, SystemIO, 0x0400, 0x80)
    Field (IOCC, ByteAcc, NoLock, Preserve)
    {
        Offset (0x01), 
            ,   2, 
        RTCS,   1
    }

    Name (PRWP, Package (0x02)
    {
        Zero, 
        Zero
    })
    Method (GPRW, 2, NotSerialized)
    {
        PRWP [Zero] = Arg0
        PRWP [One] = Arg1
        If ((DAS3 == Zero))
        {
            If ((Arg1 <= 0x03))
            {
                PRWP [One] = Zero
            }
        }

        Return (PRWP) /* \PRWP */
    }

    Method (SPTS, 1, NotSerialized)
    {
        If ((Arg0 == 0x03))
        {
            RSTU = Zero
        }

        CLPS = One
        SLPS = One
        PEWS = PEWS /* \PEWS */
    }

    Method (SWAK, 1, NotSerialized)
    {
        If ((Arg0 == 0x03))
        {
            RSTU = One
        }

        PEWS = PEWS /* \PEWS */
        PEWD = Zero
        If (((Arg0 == 0x03) || (Arg0 == 0x04)))
        {
            Notify (\_SB.PWRB, 0x02) // Device Wake
        }
    }

    Method (TPST, 1, Serialized)
    {
        M000 (Arg0)
    }

    OperationRegion (GNVS, SystemMemory, 0x5AF3EA98, 0x00000196)
    Field (GNVS, AnyAcc, NoLock, Preserve)
    {
        SMIF,   8, 
        PRM0,   8, 
        PRM1,   8, 
        BRTL,   8, 
        TLST,   8, 
        IGDS,   8, 
        LCDA,   16, 
        CSTE,   16, 
        NSTE,   16, 
        CADL,   16, 
        PADL,   16, 
        LIDS,   8, 
        PWRS,   8, 
        BVAL,   32, 
        ADDL,   16, 
        BCMD,   8, 
        SBFN,   8, 
        DID,    32, 
        INFO,   2048, 
        TOML,   8, 
        TOMH,   8, 
        CEBP,   8, 
        C0LS,   8, 
        C1LS,   8, 
        C0HS,   8, 
        C1HS,   8, 
        ROMS,   32, 
        MUXF,   8, 
        PDDN,   8, 
        CNSB,   8, 
        RDHW,   8, 
        DAS3,   8, 
        TNBH,   8, 
        TCP0,   8, 
        TCP1,   8, 
        ATNB,   8, 
        PCP0,   8, 
        PCP1,   8, 
        PWMN,   8, 
        LPTY,   8, 
        M92D,   8, 
        WKPM,   8, 
        ALST,   8, 
        AFUC,   8, 
        EXUS,   8, 
        GV0E,   8, 
        WLSH,   8, 
        TSSS,   8, 
        AOZP,   8, 
        TZFG,   8, 
        BPS0,   8, 
        NAPC,   8, 
        PCBA,   32, 
        PCBL,   32, 
        WLAN,   8, 
        BLTH,   8, 
        GPSS,   8, 
        NFCS,   8, 
        SBTY,   8, 
        BDID,   16, 
        MWTT,   8, 
        ACPM,   8, 
        KBCS,   8, 
        ACEC,   8, 
        DPTC,   8, 
        ECTL,   8, 
        MM64,   8, 
        HMB1,   64, 
        HMB2,   64, 
        HMM1,   64, 
        HMM2,   64, 
        HML1,   64, 
        HML2,   64, 
        WOVS,   8, 
        TCNT,   8, 
        TOPM,   32, 
        MB32,   32, 
        ML32,   32
    }

    OperationRegion (OGNS, SystemMemory, 0x5AF3ED18, 0x00000028)
    Field (OGNS, AnyAcc, Lock, Preserve)
    {
        OG00,   8, 
        OG01,   8, 
        M2WL,   8, 
        THPN,   8, 
        PBAR,   8, 
        THPD,   8, 
        DTEN,   8, 
        SDMO,   8, 
        TBEN,   8, 
        TBNH,   8, 
        RV2I,   8, 
        ISDS,   8, 
        PSEL,   8, 
        TPPL,   16, 
        TRCF,   16, 
        HWKL,   8, 
        MGSB,   8, 
        MGTT,   8, 
        MGUP,   8, 
        MGHD,   8, 
        MGPD,   8, 
        MGCA,   8, 
        MGAU,   8, 
        MGWF,   8, 
        MGBT,   8, 
        MGFP,   8, 
        MGTH,   8, 
        MGTB,   8, 
        MGSL,   8, 
        MGVT,   8, 
        MGWL,   8, 
        MGKB,   8, 
        MGLP,   8, 
        MGRU,   8, 
        MGFU,   8, 
        MGDP,   8, 
        MGWW,   8, 
        MGEM,   8
    }

    Method (SCMP, 2, NotSerialized)
    {
        Name (STG1, Buffer (0x50){})
        Name (STG2, Buffer (0x50){})
        STG1 = Arg0
        STG2 = Arg1
        If ((SizeOf (Arg0) != SizeOf (Arg1)))
        {
            Return (Zero)
        }

        Local0 = Zero
        While ((Local0 < SizeOf (Arg0)))
        {
            If ((DerefOf (STG1 [Local0]) != DerefOf (STG2 [Local0]
                )))
            {
                Return (Zero)
            }

            Local0++
        }

        Return (One)
    }

    Name (WNOS, Zero)
    Name (MYOS, Zero)
    Name (HTTS, Zero)
    Name (OSTB, Ones)
    Name (TPOS, Zero)
    Name (LINX, Zero)
    Name (OSSP, Zero)
    Method (SEQL, 2, Serialized)
    {
        Local0 = SizeOf (Arg0)
        Local1 = SizeOf (Arg1)
        If ((Local0 != Local1))
        {
            Return (Zero)
        }

        Name (BUF0, Buffer (Local0){})
        BUF0 = Arg0
        Name (BUF1, Buffer (Local0){})
        BUF1 = Arg1
        Local2 = Zero
        While ((Local2 < Local0))
        {
            Local3 = DerefOf (BUF0 [Local2])
            Local4 = DerefOf (BUF1 [Local2])
            If ((Local3 != Local4))
            {
                Return (Zero)
            }

            Local2++
        }

        Return (One)
    }

    Method (OSTP, 0, NotSerialized)
    {
        If ((OSTB == Ones))
        {
            If (CondRefOf (\_OSI, Local0))
            {
                M460 ("PLA-ASL-\\OSTP \\_OSI exist\n", Zero, Zero, Zero, Zero, Zero, Zero)
                OSTB = Zero
                TPOS = Zero
                If (_OSI ("Windows 2001"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2001", Zero, Zero, Zero, Zero, Zero)
                    OSTB = 0x08
                    TPOS = 0x08
                }

                If (_OSI ("Windows 2001.1"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2001.1", Zero, Zero, Zero, Zero, Zero)
                    OSTB = 0x20
                    TPOS = 0x20
                }

                If (_OSI ("Windows 2001 SP1"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2001 SP1", Zero, Zero, Zero, Zero, Zero)
                    OSTB = 0x10
                    TPOS = 0x10
                }

                If (_OSI ("Windows 2001 SP2"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2001 SP2", Zero, Zero, Zero, Zero, Zero)
                    OSTB = 0x11
                    TPOS = 0x11
                }

                If (_OSI ("Windows 2001 SP3"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2001 SP3", Zero, Zero, Zero, Zero, Zero)
                    OSTB = 0x12
                    TPOS = 0x12
                }

                If (_OSI ("Windows 2006"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2006", Zero, Zero, Zero, Zero, Zero)
                    OSTB = 0x40
                    TPOS = 0x40
                }

                If (_OSI ("Windows 2006 SP1"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2006 SP1", Zero, Zero, Zero, Zero, Zero)
                    OSTB = 0x41
                    TPOS = 0x41
                    OSSP = One
                }

                If (_OSI ("Windows 2009"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2009", Zero, Zero, Zero, Zero, Zero)
                    OSSP = One
                    OSTB = 0x50
                    TPOS = 0x50
                }

                If (_OSI ("Windows 2012"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2012", Zero, Zero, Zero, Zero, Zero)
                    OSSP = One
                    OSTB = 0x60
                    TPOS = 0x60
                }

                If (_OSI ("Windows 2013"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2013", Zero, Zero, Zero, Zero, Zero)
                    OSSP = One
                    OSTB = 0x61
                    TPOS = 0x61
                }

                If (_OSI ("Windows 2015"))
                {
                    M460 ("PLA-ASL-\\OSTP Call _OSI(%S) = TRUE\n", "Windows 2015", Zero, Zero, Zero, Zero, Zero)
                    OSSP = One
                    OSTB = 0x70
                    TPOS = 0x70
                }
            }
            Else
            {
                M460 ("PLA-ASL-\\OSTP \\_OSI does NOT exist\n", Zero, Zero, Zero, Zero, Zero, Zero)
                If (CondRefOf (\_OS, Local0))
                {
                    M460 ("PLA-ASL-\\OSTP \\_OS exist\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    If (SEQL (_OS, "Microsoft Windows"))
                    {
                        M460 ("PLA-ASL-\\OSTP Call SEQL \\_OS == (%S)\n", "Microsoft Windows", Zero, Zero, Zero, Zero, Zero)
                        OSTB = One
                        TPOS = One
                    }
                    ElseIf (SEQL (_OS, "Microsoft WindowsME: Millennium Edition"))
                    {
                        M460 ("PLA-ASL-\\OSTP Call SEQL \\_OS == (%S)\n", "Microsoft WindowsME: Millennium Edition", Zero, Zero, Zero, Zero, Zero)
                        OSTB = 0x02
                        TPOS = 0x02
                    }
                    ElseIf (SEQL (_OS, "Microsoft Windows NT"))
                    {
                        M460 ("PLA-ASL-\\OSTP Call SEQL \\_OS == (%S)\n", "Microsoft Windows NT", Zero, Zero, Zero, Zero, Zero)
                        OSTB = 0x04
                        TPOS = 0x04
                    }
                    Else
                    {
                        M460 ("PLA-ASL-\\OSTP Call SEQL \\_OS != (%S)\n", "Microsoft Windows", Zero, Zero, Zero, Zero, Zero)
                        OSTB = Zero
                        TPOS = Zero
                    }
                }
                Else
                {
                    M460 ("PLA-ASL-\\OSTP \\_OS does NOT exist\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    OSTB = Zero
                    TPOS = Zero
                }
            }
        }

        M460 ("PLA-ASL-\\OSTP TPOS = 0x%X, Return OSTB = 0x%X\n", TPOS, OSTB, Zero, Zero, Zero, Zero)
        Return (OSTB) /* \OSTB */
    }

    Name (BUFN, Zero)
    Name (MBUF, Buffer (0x1000){})
    OperationRegion (MDBG, SystemMemory, 0x5AECF018, 0x00001004)
    Field (MDBG, AnyAcc, Lock, Preserve)
    {
        MDG0,   32768
    }

    Method (DB2H, 1, Serialized)
    {
        SHOW (Arg0)
        MDGC (0x20)
        MDG0 = MBUF /* \MBUF */
    }

    Method (DW2H, 1, Serialized)
    {
        Local0 = Arg0
        Local1 = (Arg0 >> 0x08)
        Local0 &= 0xFF
        Local1 &= 0xFF
        DB2H (Local1)
        BUFN--
        DB2H (Local0)
    }

    Method (DD2H, 1, Serialized)
    {
        Local0 = Arg0
        Local1 = (Arg0 >> 0x10)
        Local0 &= 0xFFFF
        Local1 &= 0xFFFF
        DW2H (Local1)
        BUFN--
        DW2H (Local0)
    }

    Method (MBGS, 1, Serialized)
    {
        Local0 = SizeOf (Arg0)
        Name (BUFS, Buffer (Local0){})
        BUFS = Arg0
        MDGC (0x20)
        While (Local0)
        {
            MDGC (DerefOf (BUFS [(SizeOf (Arg0) - Local0)]))
            Local0--
        }

        MDG0 = MBUF /* \MBUF */
    }

    Method (SHOW, 1, Serialized)
    {
        MDGC (NTOC ((Arg0 >> 0x04)))
        MDGC (NTOC (Arg0))
    }

    Method (LINE, 0, Serialized)
    {
        Local0 = BUFN /* \BUFN */
        Local0 &= 0x0F
        While (Local0)
        {
            MDGC (Zero)
            Local0++
            Local0 &= 0x0F
        }
    }

    Method (MDGC, 1, Serialized)
    {
        MBUF [BUFN] = Arg0
        BUFN += One
        If ((BUFN > 0x0FFF))
        {
            BUFN &= 0x0FFF
            UP_L (One)
        }
    }

    Method (UP_L, 1, Serialized)
    {
        Local2 = Arg0
        Local2 <<= 0x04
        MOVE (Local2)
        Local3 = (0x1000 - Local2)
        While (Local2)
        {
            MBUF [Local3] = Zero
            Local3++
            Local2--
        }
    }

    Method (MOVE, 1, Serialized)
    {
        Local4 = Arg0
        BUFN = Zero
        Local5 = (0x1000 - Local4)
        While (Local5)
        {
            Local5--
            MBUF [BUFN] = DerefOf (MBUF [Local4])
            BUFN++
            Local4++
        }
    }

    Method (NTOC, 1, Serialized)
    {
        Local0 = (Arg0 & 0x0F)
        If ((Local0 < 0x0A))
        {
            Local0 += 0x30
        }
        Else
        {
            Local0 += 0x37
        }

        Return (Local0)
    }

    Scope (_SB)
    {
        Device (PLTF)
        {
            Name (_HID, "ACPI0010" /* Processor Container Device */)  // _HID: Hardware ID
            Name (_CID, EisaId ("PNP0A05") /* Generic Container Device */)  // _CID: Compatible ID
            Name (_UID, One)  // _UID: Unique ID
            Device (C000)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, Zero)  // _UID: Unique ID
            }

            Device (C001)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, One)  // _UID: Unique ID
            }

            Device (C002)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x02)  // _UID: Unique ID
            }

            Device (C003)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x03)  // _UID: Unique ID
            }

            Device (C004)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x04)  // _UID: Unique ID
            }

            Device (C005)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x05)  // _UID: Unique ID
            }

            Device (C006)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x06)  // _UID: Unique ID
            }

            Device (C007)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x07)  // _UID: Unique ID
            }

            Device (C008)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x08)  // _UID: Unique ID
            }

            Device (C009)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x09)  // _UID: Unique ID
            }

            Device (C00A)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x0A)  // _UID: Unique ID
            }

            Device (C00B)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x0B)  // _UID: Unique ID
            }

            Device (C00C)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x0C)  // _UID: Unique ID
            }

            Device (C00D)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x0D)  // _UID: Unique ID
            }

            Device (C00E)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x0E)  // _UID: Unique ID
            }

            Device (C00F)
            {
                Name (_HID, "ACPI0007" /* Processor Device */)  // _HID: Hardware ID
                Name (_UID, 0x0F)  // _UID: Unique ID
            }
        }
    }

    Device (HWWD)
    {
        Name (_HID, EisaId ("WDT0001"))  // _HID: Hardware ID
        Name (_UID, Zero)  // _UID: Unique ID
        Name (TIME, Zero)
        Method (GFUC, 0, Serialized)
        {
            Return (0x06)
        }

        Method (OWDT, 0, Serialized)
        {
            \_SB.PCI0.LPC0.EC0.HWF0 = One
            \_SB.PCI0.LPC0.EC0.HWF1 = One
            Return (0xFF01)
        }

        Method (CWDT, 0, Serialized)
        {
            \_SB.PCI0.LPC0.EC0.HWF0 = One
            \_SB.PCI0.LPC0.EC0.HWF1 = One
            Return (0xFF02)
        }

        Method (SWDT, 1, Serialized)
        {
            TIME = Arg0
            \_SB.PCI0.LPC0.EC0.WDTL = (Arg0 & 0xFF)
            \_SB.PCI0.LPC0.EC0.WDTH = ((Arg0 & 0xFF00) >> 0x08)
            Return (Arg0)
        }

        Method (FWDT, 1, Serialized)
        {
            If ((TIME == One))
            {
                Return (0xFF04)
            }

            \_SB.PCI0.LPC0.EC0.WDTL = (TIME & 0xFF)
            \_SB.PCI0.LPC0.EC0.WDTH = ((TIME & 0xFF00) >> 0x08)
            Return (0xFF04)
        }

        Method (SSMI, 0, Serialized)
        {
            Return (0xFF05)
        }

        Method (SSXS, 1, Serialized)
        {
            Return (0xFF06)
        }

        Method (GSXS, 0, Serialized)
        {
        }
    }

    Name (_S0, Package (0x04)  // _S0_: S0 System State
    {
        Zero, 
        Zero, 
        Zero, 
        Zero
    })
    If ((CNSB == Zero))
    {
        If ((DAS3 == One))
        {
            Name (_S3, Package (0x04)  // _S3_: S3 System State
            {
                0x03, 
                0x03, 
                Zero, 
                Zero
            })
        }
    }

    Name (_S4, Package (0x04)  // _S4_: S4 System State
    {
        0x04, 
        0x04, 
        Zero, 
        Zero
    })
    Name (_S5, Package (0x04)  // _S5_: S5 System State
    {
        0x05, 
        0x05, 
        Zero, 
        Zero
    })
    Scope (_GPE)
    {
        Method (XL08, 0, NotSerialized)
        {
            TPST (0x3908)
            M460 ("PLA-ASL-\\_GPE._L08\n", Zero, Zero, Zero, Zero, Zero, Zero)
            If ((TBEN == Zero))
            {
                Notify (\_SB.PCI0.GPP1, 0x02) // Device Wake
            }
        }

        Method (XL0D, 0, NotSerialized)
        {
        }

        Method (XL0E, 0, NotSerialized)
        {
            TPST (0x390E)
            M460 ("PLA-ASL-\\_GPE._L0E\n", Zero, Zero, Zero, Zero, Zero, Zero)
            Notify (\_SB.PCI0.GPP6, 0x02) // Device Wake
        }

        Method (XL0F, 0, NotSerialized)
        {
        }
    }

    Name (PICM, Zero)
    Name (GPIC, Zero)
    Method (_PIC, 1, NotSerialized)  // _PIC: Interrupt Model
    {
        PICM = Arg0
        GPIC = Arg0
        M460 ("PLA-ASL-\\_PIC Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
        If (PICM)
        {
            \_SB.DSPI ()
            If (NAPC)
            {
                \_SB.PCI0.NAPE ()
            }
        }
    }

    Method (_PTS, 1, NotSerialized)  // _PTS: Prepare To Sleep
    {
        WSSL (Zero, Arg0)
        WCMD (0x60, One)
        SPTS (Arg0)
        M460 ("PLA-ASL-\\_PTS Start Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
        If ((Arg0 == One))
        {
            \_SB.S80H (0x51)
        }

        If ((Arg0 == 0x03))
        {
            \_SB.S80H (0x53)
            SLPS = One
            Local1 = 0x40
        }

        If ((Arg0 == 0x04))
        {
            \_SB.S80H (0x54)
            SLPS = One
            RSTU = One
            Local1 = 0x80
        }

        If ((Arg0 == 0x05))
        {
            \_SB.S80H (0x55)
            If ((WKPM == One))
            {
                PWDE = One
            }

            BCMD = 0x90
            M460 ("PLA-ASL-\\_PTS call \\_SB.BSMI(0x0)\n", Zero, Zero, Zero, Zero, Zero, Zero)
            \_SB.BSMI (Zero)
            M460 ("PLA-ASL-\\_PTS call \\_SB.GSMI(0x3)\n", Zero, Zero, Zero, Zero, Zero, Zero)
            \_SB.GSMI (0x03)
            Local1 = 0xC0
        }

        If (CondRefOf (\_SB.TPM2.PTS))
        {
            M460 ("PLA-ASL-\\_PTS call \\_SB.TPM2.PTS\n", Zero, Zero, Zero, Zero, Zero, Zero)
            \_SB.TPM2.PTS (Arg0)
        }

        M460 ("PLA-ASL-\\_PTS call \\_SB.APTS\n", Zero, Zero, Zero, Zero, Zero, Zero)
        \_SB.APTS (Arg0)
        M460 ("PLA-ASL-\\_PTS call MPTS\n", Zero, Zero, Zero, Zero, Zero, Zero)
        MPTS (Arg0)
        M460 ("PLA-ASL-\\_PTS End\n", Zero, Zero, Zero, Zero, Zero, Zero)
        WSSL (One, Arg0)
    }

    Method (_WAK, 1, NotSerialized)  // _WAK: Wake
    {
        WSSL (0x02, Arg0)
        M460 ("PLA-ASL-\\_WAK Start Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
        M460 ("PLA-ASL-\\_WAK call SWAK\n", Zero, Zero, Zero, Zero, Zero, Zero)
        SWAK (Arg0)
        M460 ("PLA-ASL-\\_WAK call \\_SB.AWAK\n", Zero, Zero, Zero, Zero, Zero, Zero)
        \_SB.AWAK (Arg0)
        If (((Arg0 == 0x03) || (Arg0 == 0x04)))
        {
            If ((GPIC != Zero))
            {
                M460 ("PLA-ASL-\\_WAK call \\_SB.DSPI\n", Zero, Zero, Zero, Zero, Zero, Zero)
                \_SB.DSPI ()
                If (NAPC)
                {
                    M460 ("PLA-ASL-\\_WAK call \\_SB.PCI0.NAPE\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    \_SB.PCI0.NAPE ()
                }
            }
        }

        If ((Arg0 == 0x03))
        {
            \_SB.S80H (0xE3)
            Notify (\_SB.PWRB, 0x02) // Device Wake
        }

        If ((Arg0 == 0x04))
        {
            \_SB.S80H (0xE4)
            Notify (\_SB.PWRB, 0x02) // Device Wake
        }

        M460 ("PLA-ASL-\\_WAK call MWAK\n", Zero, Zero, Zero, Zero, Zero, Zero)
        MWAK (Arg0)
        M460 ("PLA-ASL-\\_WAK End\n", Zero, Zero, Zero, Zero, Zero, Zero)
        WSSL (0x03, Arg0)
        Return (Zero)
    }

    Scope (_SB)
    {
        Device (PWRB)
        {
            Name (_HID, EisaId ("PNP0C0C") /* Power Button Device */)  // _HID: Hardware ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                M460 ("PLA-ASL-\\_SB.PWRB._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (0x0B)
            }
        }

        Device (PCI0)
        {
            Name (_HID, EisaId ("PNP0A08") /* PCI Express Bus */)  // _HID: Hardware ID
            Name (_CID, EisaId ("PNP0A03") /* PCI Bus */)  // _CID: Compatible ID
            Name (_UID, One)  // _UID: Unique ID
            Name (_BBN, Zero)  // _BBN: BIOS Bus Number
            Name (_ADR, Zero)  // _ADR: Address
            Name (NBRI, Zero)
            Name (NBAR, Zero)
            Name (NCMD, Zero)
            Name (PXDC, Zero)
            Name (PXLC, Zero)
            Name (PXD2, Zero)
            Name (BRI2, Zero)
            Name (BAR2, Zero)
            Name (CMD2, Zero)
            Name (XDC2, Zero)
            Name (XLC2, Zero)
            Name (XD22, Zero)
            Method (_INI, 0, NotSerialized)  // _INI: Initialize
            {
                M460 ("PLA-ASL-\\_SB.PCI0._INI Start\n", Zero, Zero, Zero, Zero, Zero, Zero)
                If ((GPIC != Zero))
                {
                    M460 ("PLA-ASL-\\_SB.PCI0._INI call \\_SB.DSPI\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    DSPI ()
                    If (NAPC)
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0._INI call \\_SB.PCI0.NAPE\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        NAPE ()
                    }
                }

                M460 ("PLA-ASL-\\_SB.PCI0._INI call \\OSTP\n", Zero, Zero, Zero, Zero, Zero, Zero)
                OSTP ()
                M460 ("PLA-ASL-\\_SB.PCI0._INI End\n", Zero, Zero, Zero, Zero, Zero, Zero)
            }

            Name (SUPP, Zero)
            Name (CTRL, Zero)
            Method (_OSC, 4, NotSerialized)  // _OSC: Operating System Capabilities
            {
                CreateDWordField (Arg0, Zero, UID0)
                CreateDWordField (Arg3, Zero, CDW1)
                CreateDWordField (Arg3, 0x04, CDW2)
                CreateDWordField (Arg3, 0x08, CDW3)
                If ((Arg2 == One))
                {
                    M460 ("PLA-ASL-\\_SB.PCI0._OSC UUID 0x%X Start  CDW1 = 0x%X\n", UID0, CDW1, Zero, Zero, Zero, Zero)
                }
                ElseIf ((Arg2 == 0x02))
                {
                    Local2 = CDW2 /* \_SB_.PCI0._OSC.CDW2 */
                    M460 ("PLA-ASL-\\_SB.PCI0._OSC UUID 0x%X Start  CDW1 = 0x%X CDW2 = 0x%X\n", UID0, CDW1, CDW2, Zero, Zero, Zero)
                }
                Else
                {
                    Local3 = CDW3 /* \_SB_.PCI0._OSC.CDW3 */
                    M460 ("PLA-ASL-\\_SB.PCI0._OSC UUID 0x%X Start  CDW1 = 0x%X CDW2 = 0x%X CDW3 = 0x%X\n", UID0, CDW1, CDW2, CDW3, Zero, Zero)
                }

                If ((Arg0 == ToUUID ("33db4d5b-1ff7-401c-9657-7441c03dd766") /* PCI Host Bridge Device */))
                {
                    SUPP = CDW2 /* \_SB_.PCI0._OSC.CDW2 */
                    CTRL = CDW3 /* \_SB_.PCI0._OSC.CDW3 */
                    If ((TBEN == One))
                    {
                        If ((TBNH != Zero))
                        {
                            CTRL &= 0xFFFFFFF5
                        }
                        Else
                        {
                            CTRL &= 0xFFFFFFF4
                        }
                    }

                    If (((SUPP & 0x16) != 0x16))
                    {
                        CTRL &= 0xFFFFFFFE
                    }

                    CTRL &= 0xFFFFFFF5
                    If (~(CDW1 & One))
                    {
                        If ((CTRL & One)){}
                        If ((CTRL & 0x04)){}
                        If ((CTRL & 0x10)){}
                    }

                    If ((Arg1 != One))
                    {
                        CDW1 |= 0x08
                    }

                    If ((CDW3 != CTRL))
                    {
                        CDW1 |= 0x10
                    }

                    CDW3 = CTRL /* \_SB_.PCI0.CTRL */
                }
                Else
                {
                    CDW1 |= 0x04
                }

                If ((Arg2 == One))
                {
                    M460 ("PLA-ASL-\\_SB.PCI0._OSC UUID 0x%X Return CDW1 = 0x%X\n", UID0, CDW1, Zero, Zero, Zero, Zero)
                }
                ElseIf ((Arg2 == 0x02))
                {
                    M460 ("PLA-ASL-\\_SB.PCI0._OSC UUID 0x%X Return CDW1 = 0x%X CDW2 = 0x%X\n", UID0, CDW1, CDW2, Zero, Zero, Zero)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.PCI0._OSC UUID 0x%X Return CDW1 = 0x%X CDW2 = 0x%X CDW3 = 0x%X\n", UID0, CDW1, CDW2, CDW3, Zero, Zero)
                }

                Return (Arg3)
            }

            Method (TOM, 0, NotSerialized)
            {
                Local0 = (TOML * 0x00010000)
                Local1 = (TOMH * 0x01000000)
                Local0 += Local1
                Return (Local0)
            }

            Name (CRES, ResourceTemplate ()
            {
                WordBusNumber (ResourceProducer, MinFixed, MaxFixed, SubDecode,
                    0x0000,             // Granularity
                    0x0000,             // Range Minimum
                    0x00FF,             // Range Maximum
                    0x0000,             // Translation Offset
                    0x0100,             // Length
                    0x00,, )
                WordIO (ResourceProducer, MinFixed, MaxFixed, PosDecode, EntireRange,
                    0x0000,             // Granularity
                    0x0000,             // Range Minimum
                    0x0CF7,             // Range Maximum
                    0x0000,             // Translation Offset
                    0x0CF8,             // Length
                    0x00,, , TypeStatic, DenseTranslation)
                WordIO (ResourceProducer, MinFixed, MaxFixed, PosDecode, EntireRange,
                    0x0000,             // Granularity
                    0x0D00,             // Range Minimum
                    0xFFFF,             // Range Maximum
                    0x0000,             // Translation Offset
                    0xF300,             // Length
                    ,, , TypeStatic, DenseTranslation)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000A0000,         // Range Minimum
                    0x000BFFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00020000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, Cacheable, ReadOnly,
                    0x00000000,         // Granularity
                    0x000C0000,         // Range Minimum
                    0x000C3FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, Cacheable, ReadOnly,
                    0x00000000,         // Granularity
                    0x000C4000,         // Range Minimum
                    0x000C7FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadOnly,
                    0x00000000,         // Granularity
                    0x000C8000,         // Range Minimum
                    0x000CBFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadOnly,
                    0x00000000,         // Granularity
                    0x000CC000,         // Range Minimum
                    0x000CFFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000D0000,         // Range Minimum
                    0x000D3FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000D4000,         // Range Minimum
                    0x000D7FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000D8000,         // Range Minimum
                    0x000DBFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000DC000,         // Range Minimum
                    0x000DFFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, Cacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000E0000,         // Range Minimum
                    0x000E3FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, Cacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000E4000,         // Range Minimum
                    0x000E7FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, Cacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000E8000,         // Range Minimum
                    0x000EBFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, Cacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x000EC000,         // Range Minimum
                    0x000EFFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00004000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0x80000000,         // Range Minimum
                    0xF7FFFFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x78000000,         // Length
                    0x00,, _Y00, AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0xFC000000,         // Range Minimum
                    0xFEAFFFFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x02B00000,         // Length
                    0x00,, _Y01, AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0xFED45000,         // Range Minimum
                    0xFED814FF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x0003C500,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0xFED81900,         // Range Minimum
                    0xFED81FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00000700,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0xFEDC0000,         // Range Minimum
                    0xFEDC0FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00001000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                DWordMemory (ResourceProducer, SubDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x00000000,         // Granularity
                    0xFEDC6000,         // Range Minimum
                    0xFEDC6FFF,         // Range Maximum
                    0x00000000,         // Translation Offset
                    0x00001000,         // Length
                    0x00,, , AddressRangeMemory, TypeStatic)
                IO (Decode16,
                    0x0CF8,             // Range Minimum
                    0x0CF8,             // Range Maximum
                    0x01,               // Alignment
                    0x08,               // Length
                    )
                QWordMemory (ResourceProducer, PosDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x0000000000000000, // Granularity
                    0x0000000000000000, // Range Minimum
                    0x0000000000000000, // Range Maximum
                    0x0000000000000000, // Translation Offset
                    0x0000000000000000, // Length
                    ,, _Y02, AddressRangeMemory, TypeStatic)
                QWordMemory (ResourceProducer, PosDecode, MinFixed, MaxFixed, NonCacheable, ReadWrite,
                    0x0000000000000000, // Granularity
                    0x0000000000000000, // Range Minimum
                    0x0000000000000000, // Range Maximum
                    0x0000000000000000, // Translation Offset
                    0x0000000000000000, // Length
                    ,, _Y03, AddressRangeMemory, TypeStatic)
            })
            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.PCI0._CRS Start\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateDWordField (CRES, \_SB.PCI0._Y00._MIN, BTMN)  // _MIN: Minimum Base Address
                CreateDWordField (CRES, \_SB.PCI0._Y00._MAX, BTMX)  // _MAX: Maximum Base Address
                CreateDWordField (CRES, \_SB.PCI0._Y00._LEN, BTLN)  // _LEN: Length
                CreateDWordField (CRES, \_SB.PCI0._Y01._MIN, BTN1)  // _MIN: Minimum Base Address
                CreateDWordField (CRES, \_SB.PCI0._Y01._MAX, BTX1)  // _MAX: Maximum Base Address
                CreateDWordField (CRES, \_SB.PCI0._Y01._LEN, BTL1)  // _LEN: Length
                BTMN = MB32 /* \MB32 */
                BTMX = ((MB32 + ML32) - One)
                BTLN = ML32 /* \ML32 */
                If ((TOPM != Zero))
                {
                    BTX1 = TOPM /* \TOPM */
                }

                BTN1 = (PCBL + One)
                BTL1 = (BTX1 - BTN1) /* \_SB_.PCI0._CRS.BTN1 */
                BTL1 += One
                If ((MM64 == One))
                {
                    CreateQWordField (CRES, \_SB.PCI0._Y02._MIN, M1MN)  // _MIN: Minimum Base Address
                    CreateQWordField (CRES, \_SB.PCI0._Y02._MAX, M1MX)  // _MAX: Maximum Base Address
                    CreateQWordField (CRES, \_SB.PCI0._Y02._LEN, M1LN)  // _LEN: Length
                    M1MN = HMB1 /* \HMB1 */
                    M1MX = HMM1 /* \HMM1 */
                    M1LN = HML1 /* \HML1 */
                    CreateQWordField (CRES, \_SB.PCI0._Y03._MIN, M2MN)  // _MIN: Minimum Base Address
                    CreateQWordField (CRES, \_SB.PCI0._Y03._MAX, M2MX)  // _MAX: Maximum Base Address
                    CreateQWordField (CRES, \_SB.PCI0._Y03._LEN, M2LN)  // _LEN: Length
                    M2MN = HMB2 /* \HMB2 */
                    M2MX = HMM2 /* \HMM2 */
                    M2LN = HML2 /* \HML2 */
                }

                M460 ("PLA-ASL-\\_SB.PCI0._CRS End\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (CRES) /* \_SB_.PCI0.CRES */
            }

            Device (MEMR)
            {
                Name (_HID, EisaId ("PNP0C02") /* PNP Motherboard Resources */)  // _HID: Hardware ID
                Name (MEM1, ResourceTemplate ()
                {
                    Memory32Fixed (ReadWrite,
                        0x00000000,         // Address Base
                        0x00000000,         // Address Length
                        _Y04)
                    Memory32Fixed (ReadWrite,
                        0x00000000,         // Address Base
                        0x00000000,         // Address Length
                        _Y05)
                    Memory32Fixed (ReadWrite,
                        0x00000000,         // Address Base
                        0x00000000,         // Address Length
                        )
                })
                Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
                {
                    M460 ("PLA-ASL-\\_SB.PCI0.MEMR._CRS Start\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    CreateDWordField (MEM1, \_SB.PCI0.MEMR._Y04._BAS, MB01)  // _BAS: Base Address
                    CreateDWordField (MEM1, \_SB.PCI0.MEMR._Y04._LEN, ML01)  // _LEN: Length
                    CreateDWordField (MEM1, \_SB.PCI0.MEMR._Y05._BAS, MB02)  // _BAS: Base Address
                    CreateDWordField (MEM1, \_SB.PCI0.MEMR._Y05._LEN, ML02)  // _LEN: Length
                    If (GPIC)
                    {
                        MB01 = 0xFEC00000
                        MB02 = 0xFEE00000
                        ML01 = 0x1000
                        If (NAPC)
                        {
                            ML01 += 0x1000
                        }

                        ML02 = 0x1000
                    }

                    M460 ("PLA-ASL-\\_SB.PCI0.MEMR._CRS End\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (MEM1) /* \_SB_.PCI0.MEMR.MEM1 */
                }
            }

            Mutex (NAPM, 0x00)
            Method (NAPE, 0, NotSerialized)
            {
                Acquire (NAPM, 0xFFFF)
                Local0 = (PCBA + 0xB8)
                OperationRegion (VARM, SystemMemory, Local0, 0x08)
                Field (VARM, DWordAcc, NoLock, Preserve)
                {
                    NAPX,   32, 
                    NAPD,   32
                }

                Local1 = NAPX /* \_SB_.PCI0.NAPE.NAPX */
                NAPX = 0x14300000
                Local0 = NAPD /* \_SB_.PCI0.NAPE.NAPD */
                Local0 &= 0xFFFFFFEF
                NAPD = Local0
                NAPX = Local1
                Release (NAPM)
            }

            Method (PXCR, 3, Serialized)
            {
                M460 ("PLA-ASL-_SB.PCI0.GPPX.PXCR\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Local0 = Zero
                Local1 = M017 (Arg0, Arg1, Arg2, 0x34, Zero, 0x08)
                While ((Local1 != Zero))
                {
                    Local2 = M017 (Arg0, Arg1, Arg2, Local1, Zero, 0x08)
                    If (((Local2 == Zero) || (Local2 == 0xFF)))
                    {
                        Break
                    }

                    If ((Local2 == 0x10))
                    {
                        Local0 = Local1
                        Break
                    }

                    Local1 = M017 (Arg0, Arg1, Arg2, (Local1 + One), Zero, 0x08)
                }

                Return (Local0)
            }

            Method (SPCF, 1, Serialized)
            {
                M460 ("PLA-ASL-_SB.PCI0.GPPX.SPCF\n", Zero, Zero, Zero, Zero, Zero, Zero)
                If ((Arg0 == 0x00020004))
                {
                    M460 ("PLA-ASL-_SB.PCI0.GPPX.SPCF NVMe 1\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Local0 = M019 (Zero, (Arg0 >> 0x10), (Arg0 & 0xFF), 
                        0x18)
                    NBRI = ((Local0 & 0xFF00) >> 0x08)
                    NCMD = M019 (NBRI, Zero, Zero, 0x04)
                    NBAR = M019 (NBRI, Zero, Zero, 0x10)
                    Local1 = PXCR (NBRI, Zero, Zero)
                    PXDC = M019 (NBRI, Zero, Zero, (Local1 + 0x08))
                    PXLC = M019 (NBRI, Zero, Zero, (Local1 + 0x10))
                    PXD2 = M019 (NBRI, Zero, Zero, (Local1 + 0x28))
                }
                Else
                {
                    M460 ("PLA-ASL-_SB.PCI0.GPPX.SPCF NVMe 2\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Local0 = M019 (Zero, (Arg0 >> 0x10), (Arg0 & 0xFF), 
                        0x18)
                    BRI2 = ((Local0 & 0xFF00) >> 0x08)
                    CMD2 = M019 (BRI2, Zero, Zero, 0x04)
                    BAR2 = M019 (BRI2, Zero, Zero, 0x10)
                    Local1 = PXCR (BRI2, Zero, Zero)
                    XDC2 = M019 (BRI2, Zero, Zero, (Local1 + 0x08))
                    XLC2 = M019 (BRI2, Zero, Zero, (Local1 + 0x10))
                    XD22 = M019 (BRI2, Zero, Zero, (Local1 + 0x28))
                }
            }

            Method (RPCF, 1, Serialized)
            {
                M460 ("PLA-ASL-_SB.PCI0.GPPX.RPCF\n", Zero, Zero, Zero, Zero, Zero, Zero)
                If ((Arg0 == 0x00020004))
                {
                    M460 ("PLA-ASL-_SB.PCI0.GPPX.RPCF NVMe 1\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Local1 = PXCR (NBRI, Zero, Zero)
                    M020 (NBRI, Zero, Zero, (Local1 + 0x08), PXDC)
                    M020 (NBRI, Zero, Zero, (Local1 + 0x10), (PXLC & 0xFFFFFEFC))
                    M020 (NBRI, Zero, Zero, (Local1 + 0x28), PXD2)
                    M020 (NBRI, Zero, Zero, 0x10, NBAR)
                    M020 (NBRI, Zero, Zero, 0x04, 0x06)
                }
                Else
                {
                    M460 ("PLA-ASL-_SB.PCI0.GPPX.RPCF NVMe 2\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Local1 = PXCR (BRI2, Zero, Zero)
                    M020 (BRI2, Zero, Zero, (Local1 + 0x08), XDC2)
                    M020 (BRI2, Zero, Zero, (Local1 + 0x10), (XLC2 & 0xFFFFFEFC))
                    M020 (BRI2, Zero, Zero, (Local1 + 0x28), XD22)
                    M020 (BRI2, Zero, Zero, 0x10, BAR2)
                    M020 (BRI2, Zero, Zero, 0x04, 0x06)
                }
            }

            Method (UPWD, 0, Serialized)
            {
                M460 ("PLA-ASL-_SB.PCI0.UPWD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                OperationRegion (PSMI, SystemIO, 0xB0, 0x02)
                Field (PSMI, ByteAcc, NoLock, Preserve)
                {
                    SMIC,   8, 
                    SMID,   8
                }

                SMIC = 0xE3
            }

            Name (PRB0, Package (0x14)
            {
                Package (0x04)
                {
                    0x0001FFFF, 
                    Zero, 
                    LNKA, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    One, 
                    LNKB, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    0x02, 
                    LNKC, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    0x03, 
                    LNKD, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    Zero, 
                    LNKE, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    One, 
                    LNKF, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    0x02, 
                    LNKG, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    0x03, 
                    LNKH, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    Zero, 
                    LNKA, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    One, 
                    LNKB, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    0x02, 
                    LNKC, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    0x03, 
                    LNKD, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0004FFFF, 
                    Zero, 
                    LNKE, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    Zero, 
                    LNKA, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    One, 
                    LNKB, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    0x02, 
                    LNKC, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    Zero, 
                    LNKA, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    One, 
                    LNKB, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    0x02, 
                    LNKC, , 
                    Zero
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    0x03, 
                    LNKD, , 
                    Zero
                }
            })
            Name (ARB0, Package (0x14)
            {
                Package (0x04)
                {
                    0x0001FFFF, 
                    Zero, 
                    Zero, 
                    0x10
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    One, 
                    Zero, 
                    0x11
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    0x02, 
                    Zero, 
                    0x12
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    0x03, 
                    Zero, 
                    0x13
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    Zero, 
                    Zero, 
                    0x14
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    One, 
                    Zero, 
                    0x15
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    0x02, 
                    Zero, 
                    0x16
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    0x03, 
                    Zero, 
                    0x17
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    Zero, 
                    Zero, 
                    0x10
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    One, 
                    Zero, 
                    0x11
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    0x02, 
                    Zero, 
                    0x12
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    0x03, 
                    Zero, 
                    0x13
                }, 

                Package (0x04)
                {
                    0x0004FFFF, 
                    Zero, 
                    Zero, 
                    0x14
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    Zero, 
                    Zero, 
                    0x10
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    One, 
                    Zero, 
                    0x11
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    0x02, 
                    Zero, 
                    0x12
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    Zero, 
                    Zero, 
                    0x10
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    One, 
                    Zero, 
                    0x11
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    0x02, 
                    Zero, 
                    0x12
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    0x03, 
                    Zero, 
                    0x13
                }
            })
            Name (NRB0, Package (0x14)
            {
                Package (0x04)
                {
                    0x0001FFFF, 
                    Zero, 
                    Zero, 
                    0x18
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    One, 
                    Zero, 
                    0x19
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    0x02, 
                    Zero, 
                    0x1A
                }, 

                Package (0x04)
                {
                    0x0001FFFF, 
                    0x03, 
                    Zero, 
                    0x1B
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    Zero, 
                    Zero, 
                    0x1C
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    One, 
                    Zero, 
                    0x1D
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    0x02, 
                    Zero, 
                    0x1E
                }, 

                Package (0x04)
                {
                    0x0002FFFF, 
                    0x03, 
                    Zero, 
                    0x1F
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    Zero, 
                    Zero, 
                    0x20
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    One, 
                    Zero, 
                    0x21
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    0x02, 
                    Zero, 
                    0x22
                }, 

                Package (0x04)
                {
                    0x0003FFFF, 
                    0x03, 
                    Zero, 
                    0x23
                }, 

                Package (0x04)
                {
                    0x0004FFFF, 
                    Zero, 
                    Zero, 
                    0x24
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    Zero, 
                    Zero, 
                    0x28
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    One, 
                    Zero, 
                    0x29
                }, 

                Package (0x04)
                {
                    0x0008FFFF, 
                    0x02, 
                    Zero, 
                    0x2A
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    Zero, 
                    Zero, 
                    0x10
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    One, 
                    Zero, 
                    0x11
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    0x02, 
                    Zero, 
                    0x12
                }, 

                Package (0x04)
                {
                    0x0014FFFF, 
                    0x03, 
                    Zero, 
                    0x13
                }
            })
            Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
            {
                If (PICM)
                {
                    If (NAPC)
                    {
                        Return (NRB0) /* \_SB_.PCI0.NRB0 */
                    }
                    Else
                    {
                        Return (ARB0) /* \_SB_.PCI0.ARB0 */
                    }
                }
                Else
                {
                    Return (PRB0) /* \_SB_.PCI0.PRB0 */
                }
            }

            Device (GPP0)
            {
                Name (_ADR, 0x00010001)  // _ADR: Address
                Method (_PRW, 0, NotSerialized)  // _PRW: Power Resources for Wake
                {
                    If ((WKPM == One))
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0.GPP0.RHRW Return GPRW (0x8, 0x4)\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Return (GPRW (0x08, 0x04))
                    }
                    Else
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0.GPP0.RHRW Return GPRW (0x8, 0x0)\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Return (GPRW (0x08, Zero))
                    }
                }

                Name (PR00, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKA, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKB, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKC, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKD, , 
                        Zero
                    }
                })
                Name (AR00, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x10
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x11
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x12
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x13
                    }
                })
                Name (NR00, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x18
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x19
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x1A
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x1B
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR00) /* \_SB_.PCI0.GPP0.NR00 */
                        }
                        Else
                        {
                            Return (AR00) /* \_SB_.PCI0.GPP0.AR00 */
                        }
                    }
                    Else
                    {
                        Return (PR00) /* \_SB_.PCI0.GPP0.PR00 */
                    }
                }
            }

            Device (GPP1)
            {
                Name (_ADR, 0x00010002)  // _ADR: Address
                Name (PR01, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKF, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKH, , 
                        Zero
                    }
                })
                Name (AR01, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x15
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x17
                    }
                })
                Name (NR01, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x1C
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x1D
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x1E
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x1F
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR01) /* \_SB_.PCI0.GPP1.NR01 */
                        }
                        Else
                        {
                            Return (AR01) /* \_SB_.PCI0.GPP1.AR01 */
                        }
                    }
                    Else
                    {
                        Return (PR01) /* \_SB_.PCI0.GPP1.PR01 */
                    }
                }
            }

            Device (GPP2)
            {
                Name (_ADR, 0x00010003)  // _ADR: Address
                Name (PR02, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKA, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKB, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKC, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKD, , 
                        Zero
                    }
                })
                Name (AR02, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x10
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x11
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x12
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x13
                    }
                })
                Name (NR02, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x20
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x21
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x22
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x23
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR02) /* \_SB_.PCI0.GPP2.NR02 */
                        }
                        Else
                        {
                            Return (AR02) /* \_SB_.PCI0.GPP2.AR02 */
                        }
                    }
                    Else
                    {
                        Return (PR02) /* \_SB_.PCI0.GPP2.PR02 */
                    }
                }

                Device (WWAN)
                {
                    Name (_ADR, Zero)  // _ADR: Address
                }
            }

            Device (GPP3)
            {
                Name (_ADR, 0x00010004)  // _ADR: Address
                Name (PR03, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKF, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKH, , 
                        Zero
                    }
                })
                Name (AR03, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x15
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x17
                    }
                })
                Name (NR03, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x24
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x25
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x26
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x27
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR03) /* \_SB_.PCI0.GPP3.NR03 */
                        }
                        Else
                        {
                            Return (AR03) /* \_SB_.PCI0.GPP3.AR03 */
                        }
                    }
                    Else
                    {
                        Return (PR03) /* \_SB_.PCI0.GPP3.PR03 */
                    }
                }
            }

            Device (GPP4)
            {
                Name (_ADR, 0x00010005)  // _ADR: Address
                Name (PR04, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKA, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKB, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKC, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKD, , 
                        Zero
                    }
                })
                Name (AR04, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x10
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x11
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x12
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x13
                    }
                })
                Name (NR04, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x28
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x29
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x2A
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x2B
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR04) /* \_SB_.PCI0.GPP4.NR04 */
                        }
                        Else
                        {
                            Return (AR04) /* \_SB_.PCI0.GPP4.AR04 */
                        }
                    }
                    Else
                    {
                        Return (PR04) /* \_SB_.PCI0.GPP4.PR04 */
                    }
                }
            }

            Device (GPP5)
            {
                Name (_ADR, 0x00020001)  // _ADR: Address
                Name (PR06, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKF, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKH, , 
                        Zero
                    }
                })
                Name (AR06, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x15
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x17
                    }
                })
                Name (NR06, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x2C
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x2D
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x2E
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x2F
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR06) /* \_SB_.PCI0.GPP5.NR06 */
                        }
                        Else
                        {
                            Return (AR06) /* \_SB_.PCI0.GPP5.AR06 */
                        }
                    }
                    Else
                    {
                        Return (PR06) /* \_SB_.PCI0.GPP5.PR06 */
                    }
                }

                Device (RTL8)
                {
                    Name (_ADR, Zero)  // _ADR: Address
                }

                Device (RUSB)
                {
                    Name (_ADR, 0x04)  // _ADR: Address
                }
            }

            Device (GPP6)
            {
                Name (_ADR, 0x00020002)  // _ADR: Address
                Device (WLAN)
                {
                    Name (_ADR, Zero)  // _ADR: Address
                }

                Name (PR07, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKH, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKF, , 
                        Zero
                    }
                })
                Name (AR07, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x17
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x15
                    }
                })
                Name (NR07, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x2E
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x2F
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x2C
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x2D
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR07) /* \_SB_.PCI0.GPP6.NR07 */
                        }
                        Else
                        {
                            Return (AR07) /* \_SB_.PCI0.GPP6.AR07 */
                        }
                    }
                    Else
                    {
                        Return (PR07) /* \_SB_.PCI0.GPP6.PR07 */
                    }
                }

                Device (BTH0)
                {
                    Name (_HID, "QCOM6390")  // _HID: Hardware ID
                    Name (_S4W, 0x02)  // _S4W: S4 Device Wake State
                    Name (_S0W, 0x02)  // _S0W: S0 Device Wake State
                    Method (_STA, 0, NotSerialized)  // _STA: Status
                    {
                        If ((BLTH == Zero))
                        {
                            Return (Zero)
                        }
                        Else
                        {
                            Return (0x0F)
                        }
                    }

                    Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
                    {
                        Name (UBUF, ResourceTemplate ()
                        {
                            UartSerialBusV2 (0x0001C200, DataBitsEight, StopBitsOne,
                                0xC0, LittleEndian, ParityTypeNone, FlowControlHardware,
                                0x0020, 0x0020, "\\_SB.FUR0",
                                0x00, ResourceConsumer, , Exclusive,
                                )
                            GpioInt (Edge, ActiveLow, ExclusiveAndWake, PullUp, 0x0000,
                                "\\_SB.GPIO", 0x00, ResourceConsumer, ,
                                )
                                {   // Pin list
                                    0x0004
                                }
                        })
                        Return (UBUF) /* \_SB_.PCI0.GPP6.BTH0._CRS.UBUF */
                    }
                }
            }

            Device (GPP7)
            {
                Name (_ADR, 0x00020003)  // _ADR: Address
                Name (PR08, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKH, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKF, , 
                        Zero
                    }
                })
                Name (AR08, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x17
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x15
                    }
                })
                Name (NR08, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x2E
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x2F
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x2C
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x2D
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR08) /* \_SB_.PCI0.GPP7.NR08 */
                        }
                        Else
                        {
                            Return (AR08) /* \_SB_.PCI0.GPP7.AR08 */
                        }
                    }
                    Else
                    {
                        Return (PR08) /* \_SB_.PCI0.GPP7.PR08 */
                    }
                }

                Device (DEV0)
                {
                    Name (_ADR, Zero)  // _ADR: Address
                }
            }

            Device (GPP8)
            {
                Name (_ADR, 0x00020004)  // _ADR: Address
                Name (PR09, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKC, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKD, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKA, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKB, , 
                        Zero
                    }
                })
                Name (AR09, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x12
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x13
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x10
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x11
                    }
                })
                Name (NR09, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x2A
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x2B
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x28
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x29
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR09) /* \_SB_.PCI0.GPP8.NR09 */
                        }
                        Else
                        {
                            Return (AR09) /* \_SB_.PCI0.GPP8.AR09 */
                        }
                    }
                    Else
                    {
                        Return (PR09) /* \_SB_.PCI0.GPP8.PR09 */
                    }
                }
            }

            Device (GPP9)
            {
                Name (_ADR, 0x00020005)  // _ADR: Address
                Name (PR10, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKH, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKF, , 
                        Zero
                    }
                })
                Name (AR10, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x17
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x15
                    }
                })
                Name (NR10, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x26
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x27
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x24
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x25
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR10) /* \_SB_.PCI0.GPP9.NR10 */
                        }
                        Else
                        {
                            Return (AR10) /* \_SB_.PCI0.GPP9.AR10 */
                        }
                    }
                    Else
                    {
                        Return (PR10) /* \_SB_.PCI0.GPP9.PR10 */
                    }
                }
            }

            Device (GPPA)
            {
                Name (_ADR, 0x00020006)  // _ADR: Address
                Name (PR11, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKC, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKD, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKA, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKB, , 
                        Zero
                    }
                })
                Name (AR11, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x12
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x13
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x10
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x11
                    }
                })
                Name (NR11, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x22
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x23
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x20
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x21
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR11) /* \_SB_.PCI0.GPPA.NR11 */
                        }
                        Else
                        {
                            Return (AR11) /* \_SB_.PCI0.GPPA.AR11 */
                        }
                    }
                    Else
                    {
                        Return (PR11) /* \_SB_.PCI0.GPPA.PR11 */
                    }
                }
            }

            Device (GP11)
            {
                Name (_ADR, 0x00030001)  // _ADR: Address
                Name (PR12, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKH, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKF, , 
                        Zero
                    }
                })
                Name (AR12, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x17
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x15
                    }
                })
                Name (NR12, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x1E
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x1F
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x1C
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x1D
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR12) /* \_SB_.PCI0.GP11.NR12 */
                        }
                        Else
                        {
                            Return (AR12) /* \_SB_.PCI0.GP11.AR12 */
                        }
                    }
                    Else
                    {
                        Return (PR12) /* \_SB_.PCI0.GP11.PR12 */
                    }
                }
            }

            Device (GP12)
            {
                Name (_ADR, 0x00040001)  // _ADR: Address
                Name (PR16, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKC, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKD, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKA, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKB, , 
                        Zero
                    }
                })
                Name (AR16, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x12
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x13
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x10
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x11
                    }
                })
                Name (NR16, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x22
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x23
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x20
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x21
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR16) /* \_SB_.PCI0.GP12.NR16 */
                        }
                        Else
                        {
                            Return (AR16) /* \_SB_.PCI0.GP12.AR16 */
                        }
                    }
                    Else
                    {
                        Return (PR16) /* \_SB_.PCI0.GP12.PR16 */
                    }
                }
            }

            Device (GP17)
            {
                Name (_ADR, 0x00080001)  // _ADR: Address
                Name (PR17, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKH, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKF, , 
                        Zero
                    }
                })
                Name (AR17, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x17
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x15
                    }
                })
                Name (NR17, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x26
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x27
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x24
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x25
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR17) /* \_SB_.PCI0.GP17.NR17 */
                        }
                        Else
                        {
                            Return (AR17) /* \_SB_.PCI0.GP17.AR17 */
                        }
                    }
                    Else
                    {
                        Return (PR17) /* \_SB_.PCI0.GP17.PR17 */
                    }
                }

                Device (VGA)
                {
                    Name (_ADR, Zero)  // _ADR: Address
                    Name (DOSA, Zero)
                    Method (_DOS, 1, NotSerialized)  // _DOS: Disable Output Switching
                    {
                        DOSA = Arg0
                    }

                    Method (_DOD, 0, NotSerialized)  // _DOD: Display Output Devices
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0.GP17.VGA._DOD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Return (Package (0x07)
                        {
                            0x00010110, 
                            0x00010210, 
                            0x00010220, 
                            0x00010230, 
                            0x00010240, 
                            0x00031000, 
                            0x00032000
                        })
                    }

                    Device (LCD)
                    {
                        Name (_ADR, 0x0110)  // _ADR: Address
                        Name (BCLB, Package (0x34)
                        {
                            0x5A, 
                            0x3C, 
                            0x02, 
                            0x04, 
                            0x06, 
                            0x08, 
                            0x0A, 
                            0x0C, 
                            0x0E, 
                            0x10, 
                            0x12, 
                            0x14, 
                            0x16, 
                            0x18, 
                            0x1A, 
                            0x1C, 
                            0x1E, 
                            0x20, 
                            0x22, 
                            0x24, 
                            0x26, 
                            0x28, 
                            0x2A, 
                            0x2C, 
                            0x2E, 
                            0x30, 
                            0x32, 
                            0x34, 
                            0x36, 
                            0x38, 
                            0x3A, 
                            0x3C, 
                            0x3E, 
                            0x40, 
                            0x42, 
                            0x44, 
                            0x46, 
                            0x48, 
                            0x4A, 
                            0x4C, 
                            0x4E, 
                            0x50, 
                            0x52, 
                            0x54, 
                            0x56, 
                            0x58, 
                            0x5A, 
                            0x5C, 
                            0x5E, 
                            0x60, 
                            0x62, 
                            0x64
                        })
                        Method (_BCL, 0, NotSerialized)  // _BCL: Brightness Control Levels
                        {
                            M460 ("PLA-ASL-\\_SB.PCI0.GP17.VGA.LCD._BCL\n", Zero, Zero, Zero, Zero, Zero, Zero)
                            Return (BCLB) /* \_SB_.PCI0.GP17.VGA_.LCD_.BCLB */
                        }

                        Method (_BCM, 1, NotSerialized)  // _BCM: Brightness Control Method
                        {
                            M460 ("PLA-ASL-\\_SB.PCI0.GP17.VGA.LCD._BCM Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
                            Divide ((Arg0 * 0xFF), 0x64, Local1, Local0)
                            AFN7 (Local0)
                            BRTL = Arg0
                        }
                    }
                }

                Device (PSP)
                {
                    Name (_ADR, 0x02)  // _ADR: Address
                }

                Device (ACP)
                {
                    Name (_ADR, 0x05)  // _ADR: Address
                }

                Device (HDAU)
                {
                    Name (_ADR, One)  // _ADR: Address
                }

                Method (SGOV, 2, Serialized)
                {
                    OperationRegion (PDW0, SystemMemory, Arg0, 0x04)
                    Field (PDW0, AnyAcc, NoLock, Preserve)
                    {
                            ,   22, 
                        TEMP,   1, 
                        Offset (0x04)
                    }

                    TEMP = Arg1
                }

                Device (XHC0)
                {
                    Name (_ADR, 0x03)  // _ADR: Address
                    Device (RHUB)
                    {
                        Name (_ADR, Zero)  // _ADR: Address
                        Device (PRT1)
                        {
                            Name (_ADR, One)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT1._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, Zero))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT1._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0x02, One, One, 0x03, 0x0112, Zero))
                            }
                        }

                        Device (PRT2)
                        {
                            Name (_ADR, 0x02)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT2._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, Zero))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT2._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0x02, One, 0x02, 0x03, 0x0112, Zero))
                            }
                        }

                        Device (PRT3)
                        {
                            Name (_ADR, 0x03)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT3._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, 0xFF))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT3._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0xFF, Zero, 0x03, Zero, 0x0104, Zero))
                            }

                            Device (CAM1)
                            {
                                Name (_ADR, 0x03)  // _ADR: Address
                                Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                                {
                                    M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT3.CAM1._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                    Return (M600 (One, 0xFF))
                                }

                                Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                                {
                                    M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT3.CAM1._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                    Return (M601 (0xFF, Zero, 0x03, Zero, 0x0104, Zero))
                                }
                            }
                        }

                        Device (PRT4)
                        {
                            Name (_ADR, 0x04)  // _ADR: Address
                            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
                            {
                                If ((Arg0 == ToUUID ("ea9a9c7b-7bab-468c-84fa-a9a59f8ad1cb") /* Unknown UUID */))
                                {
                                    Switch (ToInteger (Arg2))
                                    {
                                        Case (One)
                                        {
                                            SGOV (0xFED81618, Zero)
                                            Sleep (0x1E)
                                            SGOV (0xFED81618, One)
                                            Sleep (0x32)
                                            SGOV (0xFED81618, Zero)
                                            Return (Zero)
                                        }
                                        Default
                                        {
                                            Return (Zero)
                                        }

                                    }
                                }

                                Return (Buffer (One)
                                {
                                     0x00                                             // .
                                })
                            }

                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT4._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, 0xFF))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT4._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0xFF, Zero, 0x04, Zero, Zero, Zero))
                            }
                        }

                        Device (PRT5)
                        {
                            Name (_ADR, 0x05)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT5._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, 0xFF))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT5._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0xFF, Zero, 0x05, Zero, Zero, Zero))
                            }
                        }

                        Device (PRT6)
                        {
                            Name (_ADR, 0x06)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT6._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, 0x03))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT6._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0x02, One, One, 0x03, 0x0112, Zero))
                            }
                        }

                        Device (PRT7)
                        {
                            Name (_ADR, 0x07)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT7._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, 0x03))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC0.RHUB.PRT7._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0x02, One, 0x02, 0x03, 0x0112, Zero))
                            }
                        }
                    }
                }

                Device (XHC1)
                {
                    Name (_ADR, 0x04)  // _ADR: Address
                    Device (RHUB)
                    {
                        Name (_ADR, Zero)  // _ADR: Address
                        Device (PRT1)
                        {
                            Name (_ADR, One)  // _ADR: Address
                            Device (CAM0)
                            {
                                Name (_ADR, One)  // _ADR: Address
                                Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                                {
                                    M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC1.RHUB.PRT1.CAM0._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                    Return (M601 (0x04, Zero, 0x08, Zero, 0x0104, 0x00AF00E1))
                                }
                            }

                            Device (CAM1)
                            {
                                Name (_ADR, 0x03)  // _ADR: Address
                                Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                                {
                                    M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC1.RHUB.PRT1.CAM1._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                    Return (M601 (0x04, Zero, 0x08, Zero, 0x0104, 0x00AF00E1))
                                }
                            }

                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC1.RHUB.PRT1._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (Zero, 0xFF))
                            }
                        }

                        Device (PRT2)
                        {
                            Name (_ADR, 0x02)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP17.XHC1.RHUB.PRT2._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (Zero, 0xFF))
                            }
                        }
                    }
                }
            }

            Device (GP19)
            {
                Name (_ADR, 0x00080003)  // _ADR: Address
                Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
                {
                    If ((Arg0 == ToUUID ("e5c937d0-3553-4d7a-9117-ea4d19c3434d") /* Device Labeling Interface */))
                    {
                        Switch (ToInteger (Arg2))
                        {
                            Case (Zero)
                            {
                                Return (Buffer (One)
                                {
                                     0xFF                                             // .
                                })
                            }
                            Case (0x05)
                            {
                                Return (Zero)
                            }
                            Default
                            {
                                Return (Zero)
                            }

                        }
                    }
                    Else
                    {
                        Return (Buffer (One)
                        {
                             0x00                                             // .
                        })
                    }
                }

                Name (PR19, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        LNKG, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        LNKH, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        LNKE, , 
                        Zero
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        LNKF, , 
                        Zero
                    }
                })
                Name (AR19, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x16
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x17
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x14
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x15
                    }
                })
                Name (NR19, Package (0x04)
                {
                    Package (0x04)
                    {
                        0xFFFF, 
                        Zero, 
                        Zero, 
                        0x2E
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        One, 
                        Zero, 
                        0x2F
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x02, 
                        Zero, 
                        0x2C
                    }, 

                    Package (0x04)
                    {
                        0xFFFF, 
                        0x03, 
                        Zero, 
                        0x2D
                    }
                })
                Method (_PRT, 0, NotSerialized)  // _PRT: PCI Routing Table
                {
                    If (PICM)
                    {
                        If (NAPC)
                        {
                            Return (NR19) /* \_SB_.PCI0.GP19.NR19 */
                        }
                        Else
                        {
                            Return (AR19) /* \_SB_.PCI0.GP19.AR19 */
                        }
                    }
                    Else
                    {
                        Return (PR19) /* \_SB_.PCI0.GP19.PR19 */
                    }
                }

                Device (XHC2)
                {
                    Name (_ADR, Zero)  // _ADR: Address
                    Device (RHUB)
                    {
                        Name (_ADR, Zero)  // _ADR: Address
                        Device (PRT1)
                        {
                            Name (_ADR, One)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC2.RHUB.PRT1._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (Zero, 0xFF))
                            }
                        }

                        Device (PRT2)
                        {
                            Name (_ADR, 0x02)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC2.RHUB.PRT2._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (Zero, 0xFF))
                            }
                        }
                    }
                }

                Device (NHI0)
                {
                    Name (_ADR, 0x05)  // _ADR: Address
                }

                Device (XHC3)
                {
                    Name (_ADR, 0x03)  // _ADR: Address
                    Device (RHUB)
                    {
                        Name (_ADR, Zero)  // _ADR: Address
                        Device (PRT1)
                        {
                            Name (_ADR, One)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC3.RHUB.PRT1._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (Zero, 0xFF))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC3.RHUB.PRT1._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0x03, Zero, 0x0301, 0x03, 0x0112, Zero))
                            }
                        }

                        Device (PRT2)
                        {
                            Name (_ADR, 0x02)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC3.RHUB.PRT2._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (Zero, 0xFF))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC3.RHUB.PRT2._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0x03, Zero, 0x0301, 0x03, 0x0112, Zero))
                            }
                        }
                    }
                }

                Device (NHI1)
                {
                    Name (_ADR, 0x06)  // _ADR: Address
                }

                Device (XHC4)
                {
                    Name (_ADR, 0x04)  // _ADR: Address
                    Device (RHUB)
                    {
                        Name (_ADR, Zero)  // _ADR: Address
                        Device (PRT1)
                        {
                            Name (_ADR, One)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC4.RHUB.PRT1._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, 0x09))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC4.RHUB.PRT1._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0x03, One, 0x0401, 0x03, 0x0112, Zero))
                            }
                        }

                        Device (PRT2)
                        {
                            Name (_ADR, 0x02)  // _ADR: Address
                            Method (_UPC, 0, Serialized)  // _UPC: USB Port Capabilities
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC4.RHUB.PRT2._UPC\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M600 (One, 0x09))
                            }

                            Method (_PLD, 0, Serialized)  // _PLD: Physical Location of Device
                            {
                                M460 ("PLA-ASL-\\_SB.PCI0.GP19.XHC4.RHUB.PRT2._PLD\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                Return (M601 (0x03, One, 0x0401, 0x03, 0x0112, Zero))
                            }
                        }
                    }
                }
            }

            Device (HPET)
            {
                Name (_HID, EisaId ("PNP0103") /* HPET System Timer */)  // _HID: Hardware ID
                Method (_STA, 0, NotSerialized)  // _STA: Status
                {
                    If ((HPEN == One))
                    {
                        If ((OSTB >= 0x40))
                        {
                            M460 ("PLA-ASL-\\_SB.PCI0.HPET._STA = 0xF\n", Zero, Zero, Zero, Zero, Zero, Zero)
                            Return (0x0F)
                        }

                        HPEN = Zero
                        M460 ("PLA-ASL-\\_SB.PCI0.HPET._STA = 0x1\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Return (One)
                    }

                    M460 ("PLA-ASL-\\_SB.PCI0.HPET._STA 1 = 0x1\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (One)
                }

                Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
                {
                    M460 ("PLA-ASL-\\_SB.PCI0.HPET._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Name (BUF0, ResourceTemplate ()
                    {
                        IRQNoFlags ()
                            {0}
                        IRQNoFlags ()
                            {8}
                        Memory32Fixed (ReadOnly,
                            0xFED00000,         // Address Base
                            0x00000400,         // Address Length
                            _Y06)
                    })
                    CreateDWordField (BUF0, \_SB.PCI0.HPET._CRS._Y06._BAS, HPEB)  // _BAS: Base Address
                    Local0 = 0xFED00000
                    HPEB = (Local0 & 0xFFFFFC00)
                    Return (BUF0) /* \_SB_.PCI0.HPET._CRS.BUF0 */
                }
            }

            Device (SMBS)
            {
                Name (_ADR, 0x00140000)  // _ADR: Address
            }

            Device (LPC0)
            {
                Name (_ADR, 0x00140003)  // _ADR: Address
                Device (DMAC)
                {
                    Name (_HID, EisaId ("PNP0200") /* PC-class DMA Controller */)  // _HID: Hardware ID
                    Name (_CRS, ResourceTemplate ()  // _CRS: Current Resource Settings
                    {
                        IO (Decode16,
                            0x0000,             // Range Minimum
                            0x0000,             // Range Maximum
                            0x01,               // Alignment
                            0x10,               // Length
                            )
                        IO (Decode16,
                            0x0081,             // Range Minimum
                            0x0081,             // Range Maximum
                            0x01,               // Alignment
                            0x0F,               // Length
                            )
                        IO (Decode16,
                            0x00C0,             // Range Minimum
                            0x00C0,             // Range Maximum
                            0x01,               // Alignment
                            0x20,               // Length
                            )
                        DMA (Compatibility, NotBusMaster, Transfer8_16, )
                            {4}
                    })
                }

                Device (COPR)
                {
                    Name (_HID, EisaId ("PNP0C04") /* x87-compatible Floating Point Processing Unit */)  // _HID: Hardware ID
                    Name (_CRS, ResourceTemplate ()  // _CRS: Current Resource Settings
                    {
                        IO (Decode16,
                            0x00F0,             // Range Minimum
                            0x00F0,             // Range Maximum
                            0x01,               // Alignment
                            0x0F,               // Length
                            )
                        IRQNoFlags ()
                            {13}
                    })
                }

                Device (PIC)
                {
                    Name (_HID, EisaId ("PNP0000") /* 8259-compatible Programmable Interrupt Controller */)  // _HID: Hardware ID
                    Name (_CRS, ResourceTemplate ()  // _CRS: Current Resource Settings
                    {
                        IO (Decode16,
                            0x0020,             // Range Minimum
                            0x0020,             // Range Maximum
                            0x01,               // Alignment
                            0x02,               // Length
                            )
                        IO (Decode16,
                            0x00A0,             // Range Minimum
                            0x00A0,             // Range Maximum
                            0x01,               // Alignment
                            0x02,               // Length
                            )
                        IRQNoFlags ()
                            {2}
                    })
                }

                Device (RTC)
                {
                    Name (_HID, EisaId ("PNP0B00") /* AT Real-Time Clock */)  // _HID: Hardware ID
                    Name (BUF0, ResourceTemplate ()
                    {
                        IO (Decode16,
                            0x0070,             // Range Minimum
                            0x0070,             // Range Maximum
                            0x01,               // Alignment
                            0x02,               // Length
                            )
                    })
                    Name (BUF1, ResourceTemplate ()
                    {
                        IO (Decode16,
                            0x0070,             // Range Minimum
                            0x0070,             // Range Maximum
                            0x01,               // Alignment
                            0x02,               // Length
                            )
                        IRQNoFlags ()
                            {8}
                    })
                    Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
                    {
                        If ((HPEN == One))
                        {
                            Return (BUF0) /* \_SB_.PCI0.LPC0.RTC_.BUF0 */
                        }

                        Return (BUF1) /* \_SB_.PCI0.LPC0.RTC_.BUF1 */
                    }
                }

                Device (SPKR)
                {
                    Name (_HID, EisaId ("PNP0800") /* Microsoft Sound System Compatible Device */)  // _HID: Hardware ID
                    Name (_CRS, ResourceTemplate ()  // _CRS: Current Resource Settings
                    {
                        IO (Decode16,
                            0x0061,             // Range Minimum
                            0x0061,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                    })
                }

                Device (TMR)
                {
                    Name (_HID, EisaId ("PNP0100") /* PC-class System Timer */)  // _HID: Hardware ID
                    Name (BUF0, ResourceTemplate ()
                    {
                        IO (Decode16,
                            0x0040,             // Range Minimum
                            0x0040,             // Range Maximum
                            0x01,               // Alignment
                            0x04,               // Length
                            )
                    })
                    Name (BUF1, ResourceTemplate ()
                    {
                        IO (Decode16,
                            0x0040,             // Range Minimum
                            0x0040,             // Range Maximum
                            0x01,               // Alignment
                            0x04,               // Length
                            )
                        IRQNoFlags ()
                            {0}
                    })
                    Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
                    {
                        If ((HPEN == One))
                        {
                            Return (BUF0) /* \_SB_.PCI0.LPC0.TMR_.BUF0 */
                        }

                        Return (BUF1) /* \_SB_.PCI0.LPC0.TMR_.BUF1 */
                    }
                }

                Device (KBC0)
                {
                    Name (_HID, EisaId ("FUJ7401"))  // _HID: Hardware ID
                    Name (_CID, EisaId ("PNP0303") /* IBM Enhanced Keyboard (101/102-key, PS/2 Mouse) */)  // _CID: Compatible ID
                    Name (_CRS, ResourceTemplate ()  // _CRS: Current Resource Settings
                    {
                        IO (Decode16,
                            0x0060,             // Range Minimum
                            0x0060,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                        IO (Decode16,
                            0x0064,             // Range Minimum
                            0x0064,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                        Interrupt (ResourceConsumer, Edge, ActiveLow, Shared, ,, )
                        {
                            0x00000001,
                        }
                    })
                }

                Device (SYSR)
                {
                    Name (_HID, EisaId ("PNP0C02") /* PNP Motherboard Resources */)  // _HID: Hardware ID
                    Name (_UID, One)  // _UID: Unique ID
                    Name (_CRS, ResourceTemplate ()  // _CRS: Current Resource Settings
                    {
                        IO (Decode16,
                            0x0010,             // Range Minimum
                            0x0010,             // Range Maximum
                            0x01,               // Alignment
                            0x10,               // Length
                            )
                        IO (Decode16,
                            0x0072,             // Range Minimum
                            0x0072,             // Range Maximum
                            0x01,               // Alignment
                            0x02,               // Length
                            )
                        IO (Decode16,
                            0x0080,             // Range Minimum
                            0x0080,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                        IO (Decode16,
                            0x00B0,             // Range Minimum
                            0x00B0,             // Range Maximum
                            0x01,               // Alignment
                            0x02,               // Length
                            )
                        IO (Decode16,
                            0x0092,             // Range Minimum
                            0x0092,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                        IO (Decode16,
                            0x0400,             // Range Minimum
                            0x0400,             // Range Maximum
                            0x01,               // Alignment
                            0xD0,               // Length
                            )
                        IO (Decode16,
                            0x04D0,             // Range Minimum
                            0x04D0,             // Range Maximum
                            0x01,               // Alignment
                            0x02,               // Length
                            )
                        IO (Decode16,
                            0x04D6,             // Range Minimum
                            0x04D6,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                        IO (Decode16,
                            0x0C00,             // Range Minimum
                            0x0C00,             // Range Maximum
                            0x01,               // Alignment
                            0x02,               // Length
                            )
                        IO (Decode16,
                            0x0C14,             // Range Minimum
                            0x0C14,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                        IO (Decode16,
                            0x0C50,             // Range Minimum
                            0x0C50,             // Range Maximum
                            0x01,               // Alignment
                            0x03,               // Length
                            )
                        IO (Decode16,
                            0x0C6C,             // Range Minimum
                            0x0C6C,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                        IO (Decode16,
                            0x0C6F,             // Range Minimum
                            0x0C6F,             // Range Maximum
                            0x01,               // Alignment
                            0x01,               // Length
                            )
                        IO (Decode16,
                            0x0CD0,             // Range Minimum
                            0x0CD0,             // Range Maximum
                            0x01,               // Alignment
                            0x0C,               // Length
                            )
                    })
                }

                Device (MEM)
                {
                    Name (_HID, EisaId ("PNP0C01") /* System Board */)  // _HID: Hardware ID
                    Name (MSRC, ResourceTemplate ()
                    {
                        Memory32Fixed (ReadOnly,
                            0x000E0000,         // Address Base
                            0x00020000,         // Address Length
                            )
                        Memory32Fixed (ReadWrite,
                            0xFFF00000,         // Address Base
                            0x00100000,         // Address Length
                            _Y07)
                    })
                    Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
                    {
                        CreateDWordField (MSRC, \_SB.PCI0.LPC0.MEM._Y07._LEN, PSIZ)  // _LEN: Length
                        CreateDWordField (MSRC, \_SB.PCI0.LPC0.MEM._Y07._BAS, PBAS)  // _BAS: Base Address
                        PSIZ = ROMS /* \ROMS */
                        Local0 = (ROMS - One)
                        PBAS = (0xFFFFFFFF - Local0)
                        Return (MSRC) /* \_SB_.PCI0.LPC0.MEM_.MSRC */
                    }
                }

                Method (ECOK, 0, NotSerialized)
                {
                    If ((^EC0.OKEC == One))
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0.LPC0.ECOK = 1\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Return (One)
                    }
                    Else
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0.LPC0.ECOK = 0\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Return (Zero)
                    }
                }

                Device (EC0)
                {
                    Name (_HID, EisaId ("PNP0C09") /* Embedded Controller Device */)  // _HID: Hardware ID
                    Name (_GPE, 0x0B)  // _GPE: General Purpose Events
                    Method (_STA, 0, NotSerialized)  // _STA: Status
                    {
                        Return (0x0F)
                    }

                    Name (OKEC, Zero)
                    Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0.LPC0.EC0._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Name (BUF0, ResourceTemplate ()
                        {
                            IO (Decode16,
                                0x0062,             // Range Minimum
                                0x0062,             // Range Maximum
                                0x01,               // Alignment
                                0x01,               // Length
                                )
                            IO (Decode16,
                                0x0066,             // Range Minimum
                                0x0066,             // Range Maximum
                                0x01,               // Alignment
                                0x01,               // Length
                                )
                        })
                        Return (BUF0) /* \_SB_.PCI0.LPC0.EC0_._CRS.BUF0 */
                    }

                    Method (_REG, 2, NotSerialized)  // _REG: Region Availability
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0.LPC0.EC0._REG Start Arg0 = 0x%X Arg1 = 0x%X\n", ToInteger (Arg0), ToInteger (Arg1), Zero, Zero, Zero, Zero)
                        If ((Arg0 == 0x03))
                        {
                            OKEC = Arg1
                            Notify (ACAD, 0x80) // Status Change
                            Notify (BATT, 0x80) // Status Change
                            Notify (BATT, 0x81) // Information Change
                            Notify (LID, 0x80) // Status Change
                        }

                        M460 ("PLA-ASL-\\_SB.PCI0.LPC0.EC0._REG End\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    }

                    OperationRegion (PRT0, SystemIO, 0x80, 0x04)
                    Field (PRT0, DWordAcc, Lock, Preserve)
                    {
                        P80H,   32
                    }

                    Name (P80T, Zero)
                    Method (D8XH, 2, Serialized)
                    {
                        If ((Arg0 == Zero))
                        {
                            P80T = ((P80T & 0xFF00) | Arg1)
                        }

                        If ((Arg0 == One))
                        {
                            P80T = ((P80T & 0xFF) | (Arg1 << 0x08))
                        }

                        P80H = P80T /* \_SB_.PCI0.LPC0.EC0_.P80T */
                    }

                    Method (GGIV, 1, Serialized)
                    {
                        OperationRegion (PDW0, SystemMemory, Arg0, 0x04)
                        Field (PDW0, AnyAcc, NoLock, Preserve)
                        {
                            Offset (0x02), 
                            TEMP,   1, 
                            Offset (0x04)
                        }

                        Return (TEMP) /* \_SB_.PCI0.LPC0.EC0_.GGIV.TEMP */
                    }

                    Name (PRID, Zero)
                    PRID = GGIV (0xFED816A4)
                    Name (EPDD, Buffer (0x0100){})
                    CreateDWordField (EPDD, 0x04, EPD0)
                    CreateDWordField (EPDD, 0x08, EPD1)
                    CreateDWordField (EPDD, 0x0C, EPD2)
                    CreateDWordField (EPDD, 0x10, EPD3)
                    CreateDWordField (EPDD, 0x14, EPD4)
                    CreateWordField (EPDD, 0x18, EPD5)
                    CreateWordField (EPDD, 0x1A, EPD6)
                    CreateWordField (EPDD, 0x1C, EPD7)
                    CreateWordField (EPDD, 0x1E, EPD8)
                    CreateWordField (EPDD, 0x20, EPD9)
                    CreateWordField (EPDD, 0x22, EP10)
                    CreateWordField (EPDD, 0x24, EP11)
                    CreateWordField (EPDD, 0x26, EP12)
                    CreateWordField (EPDD, 0x28, EP13)
                    CreateWordField (EPDD, 0x2A, EP14)
                    CreateWordField (EPDD, 0x2C, EP15)
                    CreateWordField (EPDD, 0x2E, EP16)
                    CreateWordField (EPDD, 0x30, EP17)
                    CreateWordField (EPDD, 0x32, EP18)
                    CreateWordField (EPDD, 0x34, EP19)
                    CreateWordField (EPDD, 0x36, EP20)
                    CreateByteField (EPDD, 0x38, EP21)
                    CreateByteField (EPDD, 0x39, EP22)
                    CreateByteField (EPDD, 0x3A, EP23)
                    Name (WPPD, Buffer (0x0100){})
                    CreateByteField (WPPD, 0x02, QDDL)
                    CreateByteField (WPPD, 0x03, QDDT)
                    CreateDWordField (WPPD, 0x04, QPD0)
                    CreateDWordField (WPPD, 0x08, QPD1)
                    CreateDWordField (WPPD, 0x0C, QPD2)
                    CreateDWordField (WPPD, 0x10, QPD3)
                    CreateDWordField (WPPD, 0x14, QPD4)
                    CreateWordField (WPPD, 0x18, QPD5)
                    CreateWordField (WPPD, 0x1A, QPD6)
                    CreateWordField (WPPD, 0x1C, QPD7)
                    CreateWordField (WPPD, 0x1E, QPD8)
                    CreateWordField (WPPD, 0x20, QPD9)
                    CreateWordField (WPPD, 0x22, QP10)
                    CreateWordField (WPPD, 0x24, QP11)
                    CreateWordField (WPPD, 0x26, QP12)
                    CreateWordField (WPPD, 0x28, QP13)
                    CreateWordField (WPPD, 0x2A, QP14)
                    CreateWordField (WPPD, 0x2C, QP15)
                    CreateWordField (WPPD, 0x2E, QP16)
                    CreateWordField (WPPD, 0x30, QP17)
                    CreateWordField (WPPD, 0x32, QP18)
                    CreateWordField (WPPD, 0x34, QP19)
                    CreateWordField (WPPD, 0x36, QP20)
                    CreateByteField (WPPD, 0x38, QP21)
                    CreateByteField (WPPD, 0x39, QP22)
                    CreateByteField (WPPD, 0x3A, QP23)
                    Name (APPD, Buffer (0x0100){})
                    CreateDWordField (APPD, 0x04, YPD0)
                    CreateDWordField (APPD, 0x08, YPD1)
                    CreateDWordField (APPD, 0x0C, YPD2)
                    CreateDWordField (APPD, 0x10, YPD3)
                    CreateDWordField (APPD, 0x14, YPD4)
                    CreateWordField (APPD, 0x18, YPD5)
                    CreateWordField (APPD, 0x1A, YPD6)
                    CreateWordField (APPD, 0x1C, YPD7)
                    CreateWordField (APPD, 0x1E, YPD8)
                    CreateWordField (APPD, 0x20, YPD9)
                    CreateWordField (APPD, 0x22, YP10)
                    CreateWordField (APPD, 0x24, YP11)
                    CreateWordField (APPD, 0x26, YP12)
                    CreateWordField (APPD, 0x28, YP13)
                    CreateWordField (APPD, 0x2A, YP14)
                    CreateWordField (APPD, 0x2C, YP15)
                    CreateWordField (APPD, 0x2E, YP16)
                    CreateWordField (APPD, 0x30, YP17)
                    CreateWordField (APPD, 0x32, YP18)
                    CreateWordField (APPD, 0x34, YP19)
                    CreateWordField (APPD, 0x36, YP20)
                    CreateByteField (APPD, 0x38, YP21)
                    CreateByteField (APPD, 0x39, YP22)
                    CreateByteField (APPD, 0x3A, YP23)
                    Mutex (Z009, 0x00)
                    Mutex (QEVT, 0x00)
                    Mutex (ASM0, 0x00)
                    OperationRegion (ERAM, SystemMemory, 0xFE0B0300, 0xFF)
                    Field (ERAM, ByteAcc, Lock, Preserve)
                    {
                        ECMV,   8, 
                        ECSV,   8, 
                        ECTV,   8, 
                        ECRV,   8, 
                        Offset (0x06), 
                        ADPW,   8, 
                        Offset (0x08), 
                        FNLK,   1, 
                        FNST,   1, 
                        Offset (0x10), 
                        LSTE,   1, 
                            ,   1, 
                        PDEN,   1, 
                        Offset (0x11), 
                        Offset (0x20), 
                        TP00,   8, 
                        TP01,   8, 
                        TP02,   8, 
                        TP03,   8, 
                        TP04,   8, 
                        TP05,   8, 
                        TP06,   8, 
                        TP07,   8, 
                        TP08,   8, 
                        TP09,   8, 
                        BTST,   3, 
                        ABD3,   1, 
                        BDT0,   1, 
                        Offset (0x2B), 
                        GVOF,   1, 
                        GVUF,   1, 
                        ONOF,   1, 
                        ONUF,   1, 
                        Offset (0x2C), 
                        STNU,   8, 
                        CPDF,   1, 
                        AMDF,   1, 
                        SCDF,   1, 
                        TCDF,   1, 
                        T2DF,   1, 
                        CGDF,   1, 
                        DRDF,   1, 
                        BADF,   1, 
                        CPOF,   1, 
                        AMOF,   1, 
                        SCOF,   1, 
                        TCOF,   1, 
                        T2OF,   1, 
                        CGOF,   1, 
                        DROF,   1, 
                        BAOF,   1, 
                        CPUF,   1, 
                        AMUF,   1, 
                        SCUF,   1, 
                        TCUF,   1, 
                        T2UF,   1, 
                        CGUF,   1, 
                        DRUF,   1, 
                        BAUF,   1, 
                        Offset (0x50), 
                        Offset (0x60), 
                        BTOI,   64, 
                        Offset (0x6C), 
                        KLHB,   8, 
                        KLLB,   8, 
                        Offset (0x7E), 
                        SSDP,   1, 
                        HLRF,   1, 
                        HLCK,   1, 
                        D3ON,   1, 
                        D3OF,   1, 
                        Offset (0x80), 
                        ACIN,   1, 
                        BTIN,   1, 
                        PWRV,   6, 
                        BTMN,   8, 
                        BTSN,   16, 
                        BTDC,   16, 
                        BTDV,   16, 
                        BTFC,   16, 
                        BTTP,   16, 
                        BTSF,   16, 
                        BTPR,   16, 
                        BTPV,   16, 
                        BTRC,   16, 
                        BFCC,   16, 
                        BTCC,   16, 
                        BTCV,   16, 
                        BTEM,   16, 
                        BTRV,   16, 
                        BRSO,   8, 
                        BASO,   8, 
                        RSA0,   16, 
                        UMAF,   1, 
                        RSA2,   1, 
                        GPTP,   1, 
                            ,   3, 
                        CPID,   1, 
                        Offset (0xA3), 
                        OSFG,   1, 
                        Offset (0xAB), 
                        LOPO,   1, 
                        Offset (0xAF), 
                        PHCC,   8, 
                        PHCT,   8, 
                        Offset (0xB6), 
                        DNON,   16, 
                        DNTW,   16, 
                        DNTH,   112, 
                        BCCT,   16, 
                        Offset (0xCC), 
                        MFDT,   16, 
                        Offset (0xD0), 
                        ASTA,   16, 
                        EUPV,   16, 
                        ELOV,   16, 
                        ICDA,   16, 
                        CADA,   16, 
                        KECD,   16, 
                        Offset (0xE0), 
                        ACCV,   16, 
                        DCCV,   16, 
                        STCP,   8, 
                        SPCP,   8, 
                        Offset (0xF0), 
                        SHDC,   8, 
                        WUPC,   8, 
                        Offset (0xF6), 
                        KBMF,   8, 
                        KBLF,   8, 
                        AKBS,   8, 
                        Offset (0xFC), 
                        WDTH,   8, 
                        WDTL,   8, 
                        HWF0,   1, 
                        HWF1,   1, 
                        HWF2,   1, 
                        HWF3,   1, 
                        HWF4,   1, 
                        HWF5,   1
                    }

                    OperationRegion (SMA2, SystemMemory, 0xFE0B0990, 0x80)
                    Field (SMA2, ByteAcc, Lock, Preserve)
                    {
                        CMDB,   8, 
                        STAT,   8, 
                        NUMB,   8, 
                        DAT0,   8, 
                        DAT1,   8, 
                        DAT2,   8
                    }

                    OperationRegion (ERM2, EmbeddedControl, Zero, 0xFF)
                    Field (ERM2, ByteAcc, Lock, Preserve)
                    {
                        Offset (0xDC), 
                        TUBF,   1
                    }

                    OperationRegion (CMDE, SystemIO, 0x62, 0x0B)
                    Field (CMDE, ByteAcc, Lock, Preserve)
                    {
                        EC62,   8, 
                        Offset (0x02), 
                        Offset (0x03), 
                        Offset (0x04), 
                        EC66,   8, 
                        Offset (0x06), 
                        EC68,   8, 
                        Offset (0x08), 
                        Offset (0x09), 
                        Offset (0x0A), 
                        EC6C,   8
                    }

                    OperationRegion (CMDI, SystemIO, 0x025C, 0x02)
                    Field (CMDI, ByteAcc, Lock, Preserve)
                    {
                        E25C,   8, 
                        E25D,   8
                    }

                    Method (WIBE, 1, Serialized)
                    {
                        Local0 = 0x00010000
                        While (Local0)
                        {
                            If ((Arg0 == One))
                            {
                                Local1 = EC66 /* \_SB_.PCI0.LPC0.EC0_.EC66 */
                            }
                            ElseIf ((Arg0 == 0x02))
                            {
                                Local1 = EC6C /* \_SB_.PCI0.LPC0.EC0_.EC6C */
                            }
                            ElseIf ((Arg0 == 0x03))
                            {
                                Local1 = E25D /* \_SB_.PCI0.LPC0.EC0_.E25D */
                            }
                            Else
                            {
                                Return (0x02)
                            }

                            If (((Local1 & 0x02) == Zero))
                            {
                                Return (Zero)
                            }

                            Stall (0x0A)
                            Local0--
                        }

                        Return (One)
                    }

                    Method (WOBF, 1, Serialized)
                    {
                        Local0 = 0x00010000
                        While (Local0)
                        {
                            If ((Arg0 == One))
                            {
                                Local1 = EC66 /* \_SB_.PCI0.LPC0.EC0_.EC66 */
                            }
                            ElseIf ((Arg0 == 0x02))
                            {
                                Local1 = EC6C /* \_SB_.PCI0.LPC0.EC0_.EC6C */
                            }
                            ElseIf ((Arg0 == 0x03))
                            {
                                Local1 = E25D /* \_SB_.PCI0.LPC0.EC0_.E25D */
                            }
                            Else
                            {
                                Return (0x02)
                            }

                            If (((Local1 & One) == One))
                            {
                                Return (Zero)
                            }

                            Stall (0x0A)
                            Local0--
                        }

                        Return (One)
                    }

                    Method (WOBE, 1, Serialized)
                    {
                        Local0 = 0x00010000
                        While (Local0)
                        {
                            If ((Arg0 == One))
                            {
                                Local1 = EC66 /* \_SB_.PCI0.LPC0.EC0_.EC66 */
                            }
                            ElseIf ((Arg0 == 0x02))
                            {
                                Local1 = EC6C /* \_SB_.PCI0.LPC0.EC0_.EC6C */
                            }
                            ElseIf ((Arg0 == 0x03))
                            {
                                Local1 = E25D /* \_SB_.PCI0.LPC0.EC0_.E25D */
                            }
                            Else
                            {
                                Return (0x02)
                            }

                            If (((Local1 & One) == One))
                            {
                                If ((Arg0 == One))
                                {
                                    Local2 = EC62 /* \_SB_.PCI0.LPC0.EC0_.EC62 */
                                }
                                ElseIf ((Arg0 == 0x02))
                                {
                                    Local2 = EC68 /* \_SB_.PCI0.LPC0.EC0_.EC68 */
                                }
                                ElseIf ((Arg0 == 0x03))
                                {
                                    Local2 = E25C /* \_SB_.PCI0.LPC0.EC0_.E25C */
                                }
                                Else
                                {
                                    Return (0x02)
                                }
                            }
                            Else
                            {
                                Return (Zero)
                            }

                            Stall (0x0A)
                            Local0--
                        }

                        Return (One)
                    }

                    Method (ECMD, 2, Serialized)
                    {
                        Name (EBUF, Buffer (0x1E)
                        {
                             0x00                                             // .
                        })
                        If ((WIBE (0x02) != Zero))
                        {
                            Return (One)
                        }

                        If ((WOBE (0x02) != Zero))
                        {
                            Return (One)
                        }

                        EC6C = Arg0
                        If ((WIBE (0x02) != Zero))
                        {
                            Return (One)
                        }

                        If (((Arg1 != Zero) && (Arg1 != 0xFF)))
                        {
                            EC68 = Arg1
                            If ((WIBE (0x02) != Zero))
                            {
                                Return (One)
                            }
                        }

                        If ((WOBF (0x02) != Zero))
                        {
                            Return (One)
                        }

                        Local0 = EC68 /* \_SB_.PCI0.LPC0.EC0_.EC68 */
                        Local1 = Zero
                        While (Local0)
                        {
                            If ((WOBF (0x02) != Zero))
                            {
                                Return (One)
                            }

                            EBUF [Local1] = EC68 /* \_SB_.PCI0.LPC0.EC0_.EC68 */
                            Local1++
                            Local0--
                        }

                        Return (EBUF) /* \_SB_.PCI0.LPC0.EC0_.ECMD.EBUF */
                    }

                    Method (SRAM, 2, Serialized)
                    {
                        If ((WIBE (One) != Zero))
                        {
                            Return (One)
                        }

                        If ((WOBE (One) != Zero))
                        {
                            Return (One)
                        }

                        EC66 = 0x7E
                        If ((WIBE (One) != Zero))
                        {
                            Return (One)
                        }

                        EC62 = Arg0
                        If ((WIBE (One) != Zero))
                        {
                            Return (One)
                        }

                        EC62 = Arg1
                        If ((WIBE (One) != Zero))
                        {
                            Return (One)
                        }

                        If ((WOBF (One) != Zero))
                        {
                            Return (One)
                        }

                        Return (EC62) /* \_SB_.PCI0.LPC0.EC0_.EC62 */
                    }

                    Method (EIOC, 1, Serialized)
                    {
                        If ((WIBE (One) != Zero))
                        {
                            Return (One)
                        }

                        If ((WOBE (One) != Zero))
                        {
                            Return (One)
                        }

                        EC66 = Arg0
                    }

                    Method (ECCC, 4, Serialized)
                    {
                        Local0 = Acquire (Z009, 0x07D0)
                        If ((Local0 == Zero))
                        {
                            DAT0 = Arg1
                            DAT1 = Arg2
                            DAT2 = Arg3
                            CMDB = Arg0
                            Local0 = 0x0100
                            While ((Local0 && CMDB))
                            {
                                Sleep (0x02)
                                Local0--
                            }

                            If ((CMDB == Zero))
                            {
                                Local0 = Zero
                            }
                            Else
                            {
                                Local0 = 0xFF
                            }

                            Release (Z009)
                            Return (Local0)
                        }

                        Release (Z009)
                        Return (0xFF)
                    }

                    Method (ECRD, 1, Serialized)
                    {
                        Local0 = Acquire (Z009, 0x03E8)
                        If ((Local0 == Zero))
                        {
                            If (OKEC)
                            {
                                Local1 = DerefOf (Arg0)
                                Release (Z009)
                                Return (Local1)
                            }
                            Else
                            {
                                Release (Z009)
                            }
                        }

                        Return (Zero)
                    }

                    Method (ECWT, 2, Serialized)
                    {
                        Local0 = Acquire (Z009, 0x03E8)
                        If ((Local0 == Zero))
                        {
                            If (OKEC)
                            {
                                Arg1 = Arg0
                            }

                            Release (Z009)
                        }
                    }

                    Method (RDER, 1, Serialized)
                    {
                        Local0 = Acquire (QEVT, 0x07D0)
                        If ((Local0 == Zero))
                        {
                            Local1 = Arg0
                            Local1 &= 0xFF
                            Local2 = (Arg0 >> 0x08)
                            Local2 &= 0xFF
                            DAT0 = Local2
                            DAT1 = Local1
                            NUMB = One
                            CMDB = 0x80
                            Local0 = 0x0100
                            While ((Local0 && CMDB))
                            {
                                Sleep (0x02)
                                Local0--
                            }

                            If ((CMDB == Zero))
                            {
                                Local0 = DAT0 /* \_SB_.PCI0.LPC0.EC0_.DAT0 */
                            }
                            Else
                            {
                                Local0 = 0xFF
                            }

                            Release (QEVT)
                            Return (Local0)
                        }

                        Release (QEVT)
                        Return (0xFF)
                    }

                    Method (WTER, 2, Serialized)
                    {
                        Local0 = Acquire (QEVT, 0x07D0)
                        If ((Local0 == Zero))
                        {
                            DAT0 = 0x4D
                            CMDB = 0x29
                            Local0 = 0x0100
                            While ((Local0 && CMDB))
                            {
                                Sleep (0x02)
                                Local0--
                            }

                            If ((CMDB != Zero))
                            {
                                Local0 = 0xFF
                                Release (QEVT)
                                Return (Local0)
                            }

                            Local1 = Arg0
                            Local1 &= 0xFF
                            Local2 = (Arg0 >> 0x08)
                            Local2 &= 0xFF
                            DAT0 = Local2
                            DAT1 = Local1
                            DAT2 = Arg1
                            NUMB = One
                            CMDB = 0x81
                            Local0 = 0x0100
                            While ((Local0 && CMDB))
                            {
                                Sleep (0x02)
                                Local0--
                            }

                            If ((CMDB == Zero))
                            {
                                Local0 = Zero
                            }
                            Else
                            {
                                Local0 = 0xFF
                            }

                            Release (QEVT)
                            Return (Local0)
                        }

                        Release (QEVT)
                        Return (0xFF)
                    }

                    Method (_Q32, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x32)
                        If (!Acquire (QEVT, 0x012C))
                        {
                            If ((ACIN & One))
                            {
                                PWRS = One
                            }
                            Else
                            {
                                PWRS = Zero
                            }

                            Notify (ACAD, 0x80) // Status Change
                            Notify (BATT, 0x80) // Status Change
                            Release (QEVT)
                        }
                    }

                    Method (_Q33, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x33)
                        If (!Acquire (QEVT, 0x012C))
                        {
                            Notify (BATT, 0x80) // Status Change
                            Notify (BATT, 0x81) // Information Change
                            Release (QEVT)
                        }
                    }

                    Method (_Q19, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x19)
                        LIDS = Zero
                        Notify (LID, 0x80) // Status Change
                    }

                    Method (_Q1A, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x1A)
                        LIDS = One
                        Notify (LID, 0x80) // Status Change
                    }

                    Method (_Q30, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x30)
                        Notify (PWRB, 0x80) // Status Change
                    }

                    Method (_Q35, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x35)
                    }

                    Method (_Q36, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x36)
                    }

                    Method (_Q56, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x56)
                        WMEN = 0x02A1
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q57, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x57)
                        WMEN = 0x02A0
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q58, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x58)
                        WMEN = 0x02A6
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q62, 0, Serialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x62)
                        If ((Acquire (QEVT, 0x2000) == Zero))
                        {
                            Switch (ECRD (RefOf (KBMF)))
                            {
                                Case (0x02)
                                {
                                    WMEN = 0x02B1
                                }
                                Case (0x03)
                                {
                                    WMEN = 0x02B2
                                }
                                Case (0x04)
                                {
                                    WMEN = 0x02B3
                                }
                                Case (0x10)
                                {
                                    WMEN = 0x02B4
                                }
                                Default
                                {
                                    WMEN = 0x02B5
                                }

                            }

                            Notify (WMI1, 0xA0) // Device-Specific
                            Release (QEVT)
                        }
                    }

                    Method (_QB2, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        P80H = 0xB2
                        WMEN = 0x0297
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_QB3, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        P80H = 0xB3
                        WMEN = 0x0298
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_QB4, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        P80H = 0xB4
                        WMEN = 0x0299
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_QB5, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        P80H = 0xB5
                        WMEN = 0x029A
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_QB6, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        P80H = 0xB6
                        WMEN = 0x029B
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_QB7, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        P80H = 0xB7
                        WMEN = 0x029C
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_QB8, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        P80H = 0xB8
                        WMEN = 0x029D
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_QB9, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        P80H = 0xB9
                        WMEN = 0x029E
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Name (WMEN, Zero)
                    Method (_Q0A, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x0A)
                        Notify (^^^GP17.VGA.LCD, 0x87) // Device-Specific
                        WMEN = 0x0281
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q0B, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x0B)
                        Notify (^^^GP17.VGA.LCD, 0x86) // Device-Specific
                        WMEN = 0x0282
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q0C, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x0C)
                        WMEN = 0x02A3
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q0D, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x0C)
                        WMEN = 0x0283
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q10, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x10)
                        WMEN = 0x0287
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q11, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x11)
                        WMEN = 0x0288
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q13, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x13)
                        WMEN = 0x028A
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q15, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x15)
                        WMEN = 0x028B
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q16, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x16)
                        WMEN = 0x028E
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (_Q84, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x84)
                        WMEN = 0x02A7
                        Notify (WMI1, 0xA0) // Device-Specific
                    }

                    Method (STPF, 2, Serialized)
                    {
                        If ((DPTC == One))
                        {
                            Name (DSPL, Buffer (0x07){})
                            CreateWordField (DSPL, Zero, SSZE)
                            CreateByteField (DSPL, 0x02, PMDA)
                            CreateDWordField (DSPL, 0x03, PMDB)
                            SSZE = 0x07
                            PMDA = Arg0
                            PMDB = Arg1
                            ALIB (0x0C, DSPL)
                        }
                    }

                    Method (_QF8, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0xF8)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((EPD0 != Zero))
                            {
                                STPF (0x06, EPD0)
                                YPD0 = EPD0 /* \_SB_.PCI0.LPC0.EC0_.EPD0 */
                            }

                            If ((EPD1 != Zero))
                            {
                                STPF (0x07, EPD1)
                                YPD1 = EPD1 /* \_SB_.PCI0.LPC0.EC0_.EPD1 */
                            }

                            If ((EPD2 != Zero))
                            {
                                STPF (0x13, EPD2)
                                YPD2 = EPD2 /* \_SB_.PCI0.LPC0.EC0_.EPD2 */
                            }

                            If ((EPD3 != Zero))
                            {
                                STPF (0x05, EPD3)
                                YPD3 = EPD3 /* \_SB_.PCI0.LPC0.EC0_.EPD3 */
                            }

                            If ((EPD4 != Zero))
                            {
                                STPF (0x2E, EPD4)
                                YPD4 = EPD4 /* \_SB_.PCI0.LPC0.EC0_.EPD4 */
                            }

                            If ((EPD5 != Zero))
                            {
                                STPF (0x22, EPD5)
                                YPD5 = EPD5 /* \_SB_.PCI0.LPC0.EC0_.EPD5 */
                            }

                            If ((EPD6 != Zero))
                            {
                                STPF (0x23, EPD6)
                                YPD6 = EPD6 /* \_SB_.PCI0.LPC0.EC0_.EPD6 */
                            }

                            If ((EPD7 != Zero))
                            {
                                STPF (0x26, EPD7)
                                YPD7 = EPD7 /* \_SB_.PCI0.LPC0.EC0_.EPD7 */
                            }

                            If ((EPD8 != Zero))
                            {
                                STPF (0x27, EPD8)
                                YPD8 = EPD8 /* \_SB_.PCI0.LPC0.EC0_.EPD8 */
                            }

                            If ((EPD9 != Zero))
                            {
                                STPF (0x28, EPD9)
                                YPD9 = EPD9 /* \_SB_.PCI0.LPC0.EC0_.EPD9 */
                            }

                            If ((EP10 != Zero))
                            {
                                STPF (0x29, EP10)
                                YP10 = EP10 /* \_SB_.PCI0.LPC0.EC0_.EP10 */
                            }

                            If ((EP11 != Zero))
                            {
                                STPF (0x2A, EP11)
                                YP11 = EP11 /* \_SB_.PCI0.LPC0.EC0_.EP11 */
                            }

                            If ((EP12 != Zero))
                            {
                                STPF (0x2B, EP12)
                                YP12 = EP12 /* \_SB_.PCI0.LPC0.EC0_.EP12 */
                            }

                            If ((EP13 != Zero))
                            {
                                STPF (0x2C, EP13)
                                YP13 = EP13 /* \_SB_.PCI0.LPC0.EC0_.EP13 */
                            }

                            If ((EP14 != Zero))
                            {
                                STPF (0x2D, EP14)
                                YP14 = EP14 /* \_SB_.PCI0.LPC0.EC0_.EP14 */
                            }

                            If ((EP15 != Zero))
                            {
                                STPF (0x20, EP15)
                                YP15 = EP15 /* \_SB_.PCI0.LPC0.EC0_.EP15 */
                            }

                            If ((EP16 != Zero))
                            {
                                STPF (0x21, EP16)
                                YP16 = EP16 /* \_SB_.PCI0.LPC0.EC0_.EP16 */
                            }

                            If ((EP17 != Zero))
                            {
                                STPF (0x24, EP17)
                                YP17 = EP17 /* \_SB_.PCI0.LPC0.EC0_.EP17 */
                            }

                            If ((EP18 != Zero))
                            {
                                STPF (0x25, EP18)
                                YP18 = EP18 /* \_SB_.PCI0.LPC0.EC0_.EP18 */
                            }

                            Release (ASM0)
                        }
                    }

                    Method (UPHK, 1, Serialized)
                    {
                        M460 ("PLA-ASL-\\_SB.PCI0.LPC0.EC0.UPHK Start Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
                        Arg0 &= 0x0F
                        If (((Arg0 >= 0x02) && (Arg0 <= 0x08)))
                        {
                            Switch (Arg0)
                            {
                                Case (0x03)
                                {
                                }
                                Case (0x04)
                                {
                                }
                                Case (0x05)
                                {
                                }
                                Case (0x06)
                                {
                                }
                                Case (0x07)
                                {
                                    EIOC (0x5D)
                                }
                                Case (0x08)
                                {
                                    EIOC (0x5E)
                                }
                                Default
                                {
                                }

                            }
                        }
                    }

                    Method (M1TP, 3, Serialized)
                    {
                        If ((DPTC == One))
                        {
                            EPD1 = Arg2
                            EPD0 = Arg1
                            EPD3 = Arg0
                            YPD1 = Arg2
                            YPD0 = Arg1
                            YPD3 = Arg0
                            Name (DSPL, Buffer (0x11){})
                            CreateWordField (DSPL, Zero, SSZE)
                            CreateByteField (DSPL, 0x02, PMDO)
                            CreateDWordField (DSPL, 0x03, STPL)
                            CreateByteField (DSPL, 0x07, PMDT)
                            CreateDWordField (DSPL, 0x08, SPPT)
                            CreateByteField (DSPL, 0x0C, PMDH)
                            CreateDWordField (DSPL, 0x0D, TFPP)
                            SSZE = 0x11
                            PMDO = 0x05
                            STPL = Arg0
                            PMDT = 0x07
                            SPPT = Arg2
                            PMDH = 0x06
                            TFPP = Arg1
                            ALIB (0x0C, DSPL)
                        }
                    }

                    Method (M1PP, 3, Serialized)
                    {
                        If ((DPTC == One))
                        {
                            EPD3 = Arg0
                            EPD1 = Arg1
                            EPD0 = Arg2
                            YPD3 = Arg0
                            YPD1 = Arg1
                            YPD0 = Arg2
                            Name (DSPL, Buffer (0x11){})
                            CreateWordField (DSPL, Zero, SSZE)
                            CreateByteField (DSPL, 0x02, PMDO)
                            CreateDWordField (DSPL, 0x03, STPL)
                            CreateByteField (DSPL, 0x07, PMDT)
                            CreateDWordField (DSPL, 0x08, SPPT)
                            CreateByteField (DSPL, 0x0C, PMDH)
                            CreateDWordField (DSPL, 0x0D, TFPP)
                            SSZE = 0x11
                            PMDO = 0x05
                            STPL = Arg0
                            PMDT = 0x07
                            SPPT = Arg1
                            PMDH = 0x06
                            TFPP = Arg2
                            ALIB (0x0C, DSPL)
                        }
                    }

                    Method (M2PP, 1, Serialized)
                    {
                        If ((DPTC == One))
                        {
                            Name (DSPL, Buffer (0x07){})
                            CreateWordField (DSPL, Zero, SSZE)
                            CreateByteField (DSPL, 0x02, PMDA)
                            CreateDWordField (DSPL, 0x03, P3TL)
                            SSZE = 0x07
                            PMDA = 0x32
                            P3TL = Arg0
                            ALIB (0x0C, DSPL)
                        }
                    }

                    Method (M3PP, 1, Serialized)
                    {
                        If ((DPTC == One))
                        {
                            EPD5 = Arg0
                            YPD5 = Arg0
                            Name (DSPL, Buffer (0x07){})
                            CreateWordField (DSPL, Zero, SSZE)
                            CreateByteField (DSPL, 0x02, PMDA)
                            CreateDWordField (DSPL, 0x03, STLA)
                            SSZE = 0x07
                            PMDA = 0x22
                            STLA = Arg0
                            ALIB (0x0C, DSPL)
                        }
                    }

                    Method (M2TP, 7, Serialized)
                    {
                        If ((DPTC == One))
                        {
                            EP15 = Arg0
                            EP13 = Arg1
                            EPD7 = Arg2
                            EPD8 = Arg3
                            EPD5 = Arg4
                            EP17 = Arg5
                            EP18 = Arg6
                            YP15 = Arg0
                            YP13 = Arg1
                            YPD7 = Arg2
                            YPD8 = Arg3
                            YPD5 = Arg4
                            YP17 = Arg5
                            YP18 = Arg6
                            Name (DSPL, Buffer (0x25){})
                            CreateWordField (DSPL, Zero, SSZE)
                            CreateByteField (DSPL, 0x02, PMDA)
                            CreateDWordField (DSPL, 0x03, AAPU)
                            CreateByteField (DSPL, 0x07, PMDB)
                            CreateDWordField (DSPL, 0x08, CACT)
                            CreateByteField (DSPL, 0x0C, PMDC)
                            CreateDWordField (DSPL, 0x0D, M1CF)
                            CreateByteField (DSPL, 0x11, PMDD)
                            CreateDWordField (DSPL, 0x12, M2CF)
                            CreateByteField (DSPL, 0x16, PMDE)
                            CreateDWordField (DSPL, 0x17, STLA)
                            CreateByteField (DSPL, 0x1B, PMDF)
                            CreateDWordField (DSPL, 0x1C, EECF)
                            CreateByteField (DSPL, 0x20, PMDG)
                            CreateDWordField (DSPL, 0x21, ERCF)
                            SSZE = 0x25
                            PMDA = 0x20
                            AAPU = Arg0
                            PMDB = 0x2C
                            CACT = Arg1
                            PMDC = 0x26
                            M1CF = Arg2
                            PMDD = 0x27
                            M2CF = Arg3
                            PMDE = 0x22
                            STLA = Arg4
                            PMDF = 0x24
                            EECF = Arg5
                            PMDG = 0x25
                            ERCF = Arg6
                            ALIB (0x0C, DSPL)
                        }
                    }

                    Method (M3TP, 1, Serialized)
                    {
                        If ((DPTC == One))
                        {
                            EPD4 = Arg0
                            YPD4 = Arg0
                            Name (DSPL, Buffer (0x07){})
                            CreateWordField (DSPL, Zero, SSZE)
                            CreateByteField (DSPL, 0x02, PMDA)
                            CreateDWordField (DSPL, 0x03, MILI)
                            SSZE = 0x07
                            PMDA = 0x2E
                            MILI = Arg0
                            ALIB (0x0C, DSPL)
                        }
                    }

                    Method (SVDD, 3, Serialized)
                    {
                        If ((DPTC == One))
                        {
                            Name (DSPL, Buffer (0x11){})
                            CreateWordField (DSPL, Zero, SSZE)
                            CreateByteField (DSPL, 0x02, PMDO)
                            CreateDWordField (DSPL, 0x03, STPL)
                            CreateByteField (DSPL, 0x07, PMDT)
                            CreateDWordField (DSPL, 0x08, SPPT)
                            CreateByteField (DSPL, 0x0C, PMDH)
                            CreateDWordField (DSPL, 0x0D, TFPP)
                            SSZE = 0x11
                            PMDO = 0x0B
                            STPL = Arg0
                            PMDT = 0x0C
                            SPPT = Arg1
                            PMDH = 0x0E
                            TFPP = Arg2
                            ALIB (0x0C, DSPL)
                        }
                    }

                    Method (_Q71, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x71)
                        If (!Acquire (ASM0, 0x0300))
                        {
                            If ((PRID == One))
                            {
                                If ((DPTC == One))
                                {
                                    M1TP (0x1F40, 0x2710, 0x1F40)
                                    M2TP (0x0666, 0xFF7D, 0xD0, 0x045B, 0x2200, 0x03D7, 0x0CCD)
                                    M3TP (0x1F40)
                                    SVDD (0x00011170, 0x000222E0, 0x4650)
                                    M2PP (0xEA60)
                                }
                            }
                            ElseIf ((DPTC == One))
                            {
                                M1TP (0x1F40, 0x2710, 0x1F40)
                                M2TP (0x0666, 0xFEE2, 0xD9, 0x0460, 0x2300, 0x03D7, 0x0CCD)
                                M3TP (0x1F40)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M2PP (0xEA60)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q72, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x72)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((PRID == One))
                            {
                                If ((DPTC == One))
                                {
                                    M1TP (0x2710, 0x3A98, 0x2710)
                                    M2TP (0x0666, 0xFF7D, 0xD0, 0x045B, 0x2300, 0x03D7, 0x0CCD)
                                    M3TP (0x2710)
                                    SVDD (0x00011170, 0x000222E0, 0x4650)
                                    M2PP (0xEA60)
                                }
                            }
                            ElseIf ((DPTC == One))
                            {
                                M1TP (0x2710, 0x3A98, 0x2710)
                                M2TP (0x0666, 0xFEE2, 0xD9, 0x0460, 0x2400, 0x03D7, 0x0CCD)
                                M3TP (0x2710)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M2PP (0xEA60)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q74, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x74)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((PRID == One))
                            {
                                If ((DPTC == One))
                                {
                                    M1TP (0x61A8, 0xD6D8, 0xAFC8)
                                    M2TP (0x0666, 0xFF7D, 0xD0, 0x045B, 0x2500, 0x03D7, 0x0CCD)
                                    M3TP (0x61A8)
                                    SVDD (0x00011170, 0x000222E0, 0x4650)
                                    M2PP (0x0001D4C0)
                                }
                            }
                            ElseIf ((DPTC == One))
                            {
                                M1TP (0x61A8, 0xD6D8, 0x9C40)
                                M2TP (0x0666, 0xFEE2, 0xD9, 0x0460, 0x2600, 0x03D7, 0x0CCD)
                                M3TP (0x61A8)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M2PP (0x0001D4C0)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q73, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x73)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((PRID == One))
                            {
                                If ((DPTC == One))
                                {
                                    M1TP (0x55F0, 0xAFC8, 0x88B8)
                                    M2TP (0x0666, 0xFF7D, 0xD0, 0x045B, 0x2400, 0x03D7, 0x0CCD)
                                    M3TP (0x55F0)
                                    SVDD (0x00011170, 0x000222E0, 0x4650)
                                    M2PP (0x0001D4C0)
                                }
                            }
                            ElseIf ((DPTC == One))
                            {
                                M1TP (0x55F0, 0xAFC8, 0x88B8)
                                M2TP (0x0666, 0xFEE2, 0xD9, 0x0460, 0x2500, 0x03D7, 0x0CCD)
                                M3TP (0x55F0)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M2PP (0x0001D4C0)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q75, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x75)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((PRID == One))
                            {
                                If ((DPTC == One))
                                {
                                    M1TP (0x7530, 0xEA60, 0x88B8)
                                    M2TP (0x0666, 0xFF7D, 0xD0, 0x045B, 0x2600, 0x03D7, 0x0CCD)
                                    M3TP (0x7530)
                                    SVDD (0x00011170, 0x000222E0, 0x4650)
                                    M2PP (0x0002BF20)
                                }
                            }
                            ElseIf ((DPTC == One))
                            {
                                M1TP (0x7530, 0xEA60, 0x88B8)
                                M2TP (0x0666, 0xFEE2, 0xD9, 0x0460, 0x2700, 0x03D7, 0x0CCD)
                                M3TP (0x7530)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M2PP (0x0002BF20)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q77, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x77)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((PRID == One))
                            {
                                If ((DPTC == One))
                                {
                                    M1TP (0xAFC8, 0xFDE8, 0xC350)
                                    M2TP (0x0666, 0xFF7D, 0xD0, 0x045B, 0x2900, 0x03D7, 0x0CCD)
                                    M3TP (0xAFC8)
                                    SVDD (0x00011170, 0x000222E0, 0x4650)
                                    M2PP (0x0002BF20)
                                }
                            }
                            ElseIf ((DPTC == One))
                            {
                                M1TP (0x9C40, 0xFDE8, 0xAFC8)
                                M2TP (0x0666, 0xFEE2, 0xD9, 0x0460, 0x2900, 0x03D7, 0x0CCD)
                                M3TP (0x9C40)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M2PP (0x0002BF20)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q76, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x76)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((PRID == One))
                            {
                                If ((DPTC == One))
                                {
                                    M1TP (0x88B8, 0xFDE8, 0xAFC8)
                                    M2TP (0x0666, 0xFF7D, 0xD0, 0x045B, 0x2700, 0x03D7, 0x0CCD)
                                    M3TP (0x88B8)
                                    SVDD (0x00011170, 0x000222E0, 0x4650)
                                    M2PP (0x0002BF20)
                                }
                            }
                            ElseIf ((DPTC == One))
                            {
                                M1TP (0x88B8, 0xFDE8, 0xAFC8)
                                M2TP (0x0666, 0xFEE2, 0xD9, 0x0460, 0x2800, 0x03D7, 0x0CCD)
                                M3TP (0x88B8)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M2PP (0x0002BF20)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q41, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x41)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BTEM < 0x0B42))
                            {
                                M1PP (0x2710, 0x2710, 0x2710)
                                SVDD (0x4E20, 0x9C40, 0x1770)
                                M3TP (0x2710)
                                M2PP (0x61A8)
                                M3PP (0x2300)
                            }
                            ElseIf ((BTEM <= 0x0CA0))
                            {
                                M1PP (0x4E20, 0x4E20, 0x4E20)
                                SVDD (0x9C40, 0x00013880, 0x2EE0)
                                M3TP (0x4E20)
                                M2PP (0x00013880)
                                M3PP (0x2300)
                            }
                            Else
                            {
                                M1PP (0x4E20, 0x4E20, 0x4E20)
                                SVDD (0x9C40, 0x00013880, 0x2EE0)
                                M3TP (0x4E20)
                                M2PP (0x00011170)
                                M3PP (0x2300)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q42, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x42)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BTEM < 0x0B42))
                            {
                                M1PP (0x2EE0, 0x2EE0, 0x2EE0)
                                SVDD (0x61A8, 0xC350, 0x1F40)
                                M3TP (0x2EE0)
                                M2PP (0x7530)
                                M3PP (0x2300)
                            }
                            ElseIf ((BTEM <= 0x0CA0))
                            {
                                M1PP (0x61A8, 0x61A8, 0x61A8)
                                SVDD (0xD2F0, 0x00019A28, 0x3E80)
                                M3TP (0x61A8)
                                M2PP (0x0001ADB0)
                                M3PP (0x2300)
                            }
                            Else
                            {
                                M1PP (0x4E20, 0x4E20, 0x4E20)
                                SVDD (0xC350, 0x000186A0, 0x36B0)
                                M3TP (0x4E20)
                                M2PP (0x00013880)
                                M3PP (0x2300)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q43, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x43)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BTEM < 0x0B42))
                            {
                                M1PP (0x3A98, 0x3A98, 0x3A98)
                                SVDD (0x7530, 0xEA60, 0x2710)
                                M3TP (0x3A98)
                                M2PP (0x9C40)
                                M3PP (0x2300)
                            }
                            ElseIf ((BTEM <= 0x0CA0))
                            {
                                M1PP (0x7530, 0x7530, 0x7530)
                                SVDD (0x000101D0, 0x0001FBD0, 0x3E80)
                                M3TP (0x7530)
                                M2PP (0x0001FBD0)
                                M3PP (0x2300)
                            }
                            Else
                            {
                                M1PP (0x61A8, 0x61A8, 0x61A8)
                                SVDD (0xD2F0, 0x00019A28, 0x3E80)
                                M3TP (0x61A8)
                                M2PP (0x0001ADB0)
                                M3PP (0x2300)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q44, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x44)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BTEM < 0x0B42))
                            {
                                M1PP (0x3A98, 0x3A98, 0x3A98)
                                SVDD (0x7530, 0xEA60, 0x2710)
                                M3TP (0x3A98)
                                M2PP (0xC350)
                                M3PP (0x2300)
                            }
                            ElseIf ((BTEM <= 0x0CA0))
                            {
                                M1PP (0x7530, 0x7530, 0x88B8)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M3TP (0x7530)
                                M2PP (0x00027100)
                                M3PP (0x2300)
                            }
                            Else
                            {
                                M1PP (0x7530, 0x7530, 0x7530)
                                SVDD (0xDAC0, 0x00019A28, 0x3E80)
                                M3TP (0x7530)
                                M2PP (0x0001FBD0)
                                M3PP (0x2300)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q45, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x45)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BTEM < 0x0B42))
                            {
                                M1PP (0x3A98, 0x3A98, 0x3A98)
                                SVDD (0x7530, 0xEA60, 0x2710)
                                M3TP (0x3A98)
                                M2PP (0xC350)
                                M3PP (0x2300)
                            }
                            ElseIf ((BTEM <= 0x0CA0))
                            {
                                M1PP (0x88B8, 0x88B8, 0xAFC8)
                                SVDD (0x00011170, 0x000222E0, 0x4650)
                                M3TP (0x88B8)
                                M2PP (0x00029810)
                                M3PP (0x2300)
                            }
                            Else
                            {
                                M1PP (0x88B8, 0x88B8, 0x88B8)
                                SVDD (0x000101D0, 0x0001FBD0, 0x4650)
                                M3TP (0x88B8)
                                M2PP (0x00027100)
                                M3PP (0x2300)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q4F, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x4F)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            M1PP (0x2710, 0x2710, 0x2710)
                            M3TP (0x2710)
                            Release (ASM0)
                        }
                    }

                    Method (_Q51, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x51)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            M1PP (0x3A98, 0x3A98, 0x3A98)
                            SVDD (0x9C40, 0x00013880, 0x2EE0)
                            M3TP (0x3A98)
                            M2PP (0xEA60)
                            Release (ASM0)
                        }
                    }

                    Method (_Q52, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x52)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            M1PP (0x6D60, 0x6D60, 0x6D60)
                            SVDD (0xD2F0, 0x00019A28, 0x3E80)
                            M3TP (0x6D60)
                            M2PP (0x00015F90)
                            Release (ASM0)
                        }
                    }

                    Method (_Q53, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x53)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            M1PP (0x6D60, 0x6D60, 0x6D60)
                            SVDD (0xD2F0, 0x00019A28, 0x3E80)
                            M3TP (0x6D60)
                            M2PP (0x00015F90)
                            Release (ASM0)
                        }
                    }

                    Method (_Q54, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x54)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            M1PP (0xC350, 0xD2F0, 0xFDE8)
                            SVDD (0x00011170, 0x000222E0, 0x4650)
                            M3TP (0xC350)
                            M2PP (0x0002BF20)
                            Release (ASM0)
                        }
                    }

                    Method (_Q5F, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x5F)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            M1PP (0x3A98, 0x3A98, 0x3A98)
                            M3TP (0x3A98)
                            Release (ASM0)
                        }
                    }

                    Method (_Q4A, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x4A)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BRSO <= 0x28))
                            {
                                M1PP (0x4E20, 0x4E20, 0x4E20)
                                M3TP (0x4E20)
                            }
                            Else
                            {
                                M1PP (0x7530, 0x7530, 0x7530)
                                M3TP (0x7530)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q4B, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x4B)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BRSO <= 0x28))
                            {
                                M1PP (0x3A98, 0x3A98, 0x3A98)
                                M3TP (0x3A98)
                            }
                            Else
                            {
                                M1PP (0x61A8, 0x61A8, 0x61A8)
                                M3TP (0x61A8)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q4C, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x4C)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BRSO <= 0x28))
                            {
                                M1PP (0x2710, 0x2710, 0x2710)
                                M3TP (0x2710)
                            }
                            Else
                            {
                                M1PP (0x4E20, 0x4E20, 0x4E20)
                                M3TP (0x4E20)
                            }

                            Release (ASM0)
                        }
                    }

                    Method (_Q4D, 0, NotSerialized)  // _Qxx: EC Query, xx=0x00-0xFF
                    {
                        D8XH (Zero, 0x4D)
                        If (!Acquire (ASM0, 0x012C))
                        {
                            If ((BRSO <= 0x28))
                            {
                                M1PP (0x2710, 0x2710, 0x2710)
                                M3TP (0x2710)
                            }
                            Else
                            {
                                M1PP (0x3A98, 0x3A98, 0x3A98)
                                M3TP (0x3A98)
                            }

                            Release (ASM0)
                        }
                    }
                }

                Mutex (PSMX, 0x00)
            }
        }

        OperationRegion (PIRQ, SystemIO, 0x0C00, 0x02)
        Field (PIRQ, ByteAcc, NoLock, Preserve)
        {
            PIDX,   8, 
            PDAT,   8
        }

        IndexField (PIDX, PDAT, ByteAcc, NoLock, Preserve)
        {
            PIRA,   8, 
            PIRB,   8, 
            PIRC,   8, 
            PIRD,   8, 
            PIRE,   8, 
            PIRF,   8, 
            PIRG,   8, 
            PIRH,   8, 
            Offset (0x0C), 
            SIRA,   8, 
            SIRB,   8, 
            SIRC,   8, 
            SIRD,   8, 
            PIRS,   8, 
            Offset (0x13), 
            HDAD,   8, 
            Offset (0x17), 
            SDCL,   8, 
            Offset (0x1A), 
            SDIO,   8, 
            Offset (0x30), 
            USB1,   8, 
            Offset (0x34), 
            USB3,   8, 
            Offset (0x41), 
            SATA,   8, 
            Offset (0x62), 
            GIOC,   8, 
            Offset (0x70), 
            I2C0,   8, 
            I2C1,   8, 
            I2C2,   8, 
            I2C3,   8, 
            URT0,   8, 
            URT1,   8
        }

        OperationRegion (KBDD, SystemIO, 0x64, One)
        Field (KBDD, ByteAcc, NoLock, Preserve)
        {
            PD64,   8
        }

        Method (DSPI, 0, NotSerialized)
        {
            M460 ("PLA-ASL-\\_SB.DSPI\n", Zero, Zero, Zero, Zero, Zero, Zero)
            INTA (0x1F)
            INTB (0x1F)
            INTC (0x1F)
            INTD (0x1F)
            Local1 = PD64 /* \_SB_.PD64 */
            PIRE = 0x1F
            PIRF = 0x1F
            PIRG = 0x1F
            PIRH = 0x1F
        }

        Method (INTA, 1, NotSerialized)
        {
            M460 ("PLA-ASL-\\_SB.INTA Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
            PIRA = Arg0
            If (PICM)
            {
                HDAD = Arg0
                SDCL = Arg0
            }
        }

        Method (INTB, 1, NotSerialized)
        {
            M460 ("PLA-ASL-\\_SB.INTB Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
            PIRB = Arg0
        }

        Method (INTC, 1, NotSerialized)
        {
            M460 ("PLA-ASL-\\_SB.INTC Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
            PIRC = Arg0
            If (PICM)
            {
                USB1 = Arg0
                USB3 = Arg0
            }
        }

        Method (INTD, 1, NotSerialized)
        {
            M460 ("PLA-ASL-\\_SB.INTD Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
            PIRD = Arg0
            If (PICM)
            {
                SATA = Arg0
            }
        }

        Name (PRS1, ResourceTemplate ()
        {
            IRQ (Level, ActiveLow, Shared, )
                {3,5,6,10,11}
        })
        Name (BUFA, ResourceTemplate ()
        {
            IRQ (Level, ActiveLow, Shared, )
                {15}
        })
        Device (LNKA)
        {
            Name (_HID, EisaId ("PNP0C0F") /* PCI Interrupt Link Device */)  // _HID: Hardware ID
            Name (_UID, One)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((PIRA && (PIRA != 0x1F)))
                {
                    M460 ("PLA-ASL-\\_SB.LNKA._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x0B)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.LNKA._STA = 0x9\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x09)
                }
            }

            Method (_PRS, 0, NotSerialized)  // _PRS: Possible Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKA._PRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PRS1) /* \_SB_.PRS1 */
            }

            Method (_DIS, 0, NotSerialized)  // _DIS: Disable Device
            {
                M460 ("PLA-ASL-\\_SB.LNKA._DIS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                INTA (0x1F)
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKA._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (BUFA, One, IRQX)
                IRQX = (One << PIRA) /* \_SB_.PIRA */
                Return (BUFA) /* \_SB_.BUFA */
            }

            Method (_SRS, 1, NotSerialized)  // _SRS: Set Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKA._SRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (Arg0, One, IRA)
                FindSetRightBit (IRA, Local0)
                Local0--
                PIRA = Local0
            }
        }

        Device (LNKB)
        {
            Name (_HID, EisaId ("PNP0C0F") /* PCI Interrupt Link Device */)  // _HID: Hardware ID
            Name (_UID, 0x02)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((PIRB && (PIRB != 0x1F)))
                {
                    M460 ("PLA-ASL-\\_SB.LNKB._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x0B)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.LNKB._STA = 0x9\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x09)
                }
            }

            Method (_PRS, 0, NotSerialized)  // _PRS: Possible Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKB._PRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PRS1) /* \_SB_.PRS1 */
            }

            Method (_DIS, 0, NotSerialized)  // _DIS: Disable Device
            {
                M460 ("PLA-ASL-\\_SB.LNKB._DIS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                INTB (0x1F)
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKB._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (BUFA, One, IRQX)
                IRQX = (One << PIRB) /* \_SB_.PIRB */
                Return (BUFA) /* \_SB_.BUFA */
            }

            Method (_SRS, 1, NotSerialized)  // _SRS: Set Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKB._SRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (Arg0, One, IRA)
                FindSetRightBit (IRA, Local0)
                Local0--
                PIRB = Local0
            }
        }

        Device (LNKC)
        {
            Name (_HID, EisaId ("PNP0C0F") /* PCI Interrupt Link Device */)  // _HID: Hardware ID
            Name (_UID, 0x03)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((PIRC && (PIRC != 0x1F)))
                {
                    M460 ("PLA-ASL-\\_SB.LNKC._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x0B)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.LNKC._STA = 0x9\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x09)
                }
            }

            Method (_PRS, 0, NotSerialized)  // _PRS: Possible Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKC._PRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PRS1) /* \_SB_.PRS1 */
            }

            Method (_DIS, 0, NotSerialized)  // _DIS: Disable Device
            {
                M460 ("PLA-ASL-\\_SB.LNKC._DIS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                INTC (0x1F)
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKC._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (BUFA, One, IRQX)
                IRQX = (One << PIRC) /* \_SB_.PIRC */
                Return (BUFA) /* \_SB_.BUFA */
            }

            Method (_SRS, 1, NotSerialized)  // _SRS: Set Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKC._SRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (Arg0, One, IRA)
                FindSetRightBit (IRA, Local0)
                Local0--
                PIRC = Local0
            }
        }

        Device (LNKD)
        {
            Name (_HID, EisaId ("PNP0C0F") /* PCI Interrupt Link Device */)  // _HID: Hardware ID
            Name (_UID, 0x04)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((PIRD && (PIRD != 0x1F)))
                {
                    M460 ("PLA-ASL-\\_SB.LNKD._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x0B)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.LNKD._STA = 0x9\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x09)
                }
            }

            Method (_PRS, 0, NotSerialized)  // _PRS: Possible Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKD._PRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PRS1) /* \_SB_.PRS1 */
            }

            Method (_DIS, 0, NotSerialized)  // _DIS: Disable Device
            {
                M460 ("PLA-ASL-\\_SB.LNKD._DIS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                INTD (0x1F)
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKD._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (BUFA, One, IRQX)
                IRQX = (One << PIRD) /* \_SB_.PIRD */
                Return (BUFA) /* \_SB_.BUFA */
            }

            Method (_SRS, 1, NotSerialized)  // _SRS: Set Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKD._SRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (Arg0, One, IRA)
                FindSetRightBit (IRA, Local0)
                Local0--
                PIRD = Local0
            }
        }

        Device (LNKE)
        {
            Name (_HID, EisaId ("PNP0C0F") /* PCI Interrupt Link Device */)  // _HID: Hardware ID
            Name (_UID, 0x05)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((PIRE && (PIRE != 0x1F)))
                {
                    M460 ("PLA-ASL-\\_SB.LNKE._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x0B)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.LNKE._STA = 0x9\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x09)
                }
            }

            Method (_PRS, 0, NotSerialized)  // _PRS: Possible Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKE._PRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PRS1) /* \_SB_.PRS1 */
            }

            Method (_DIS, 0, NotSerialized)  // _DIS: Disable Device
            {
                M460 ("PLA-ASL-\\_SB.LNKE._DIS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                PIRE = 0x1F
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKE._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (BUFA, One, IRQX)
                IRQX = (One << PIRE) /* \_SB_.PIRE */
                Return (BUFA) /* \_SB_.BUFA */
            }

            Method (_SRS, 1, NotSerialized)  // _SRS: Set Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKE._SRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (Arg0, One, IRA)
                FindSetRightBit (IRA, Local0)
                Local0--
                PIRE = Local0
            }
        }

        Device (LNKF)
        {
            Name (_HID, EisaId ("PNP0C0F") /* PCI Interrupt Link Device */)  // _HID: Hardware ID
            Name (_UID, 0x06)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((PIRF && (PIRF != 0x1F)))
                {
                    M460 ("PLA-ASL-\\_SB.LNKF._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x0B)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.LNKF._STA = 0x9\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x09)
                }
            }

            Method (_PRS, 0, NotSerialized)  // _PRS: Possible Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKF._PRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PRS1) /* \_SB_.PRS1 */
            }

            Method (_DIS, 0, NotSerialized)  // _DIS: Disable Device
            {
                M460 ("PLA-ASL-\\_SB.LNKF._DIS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                PIRF = 0x1F
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKF._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (BUFA, One, IRQX)
                IRQX = (One << PIRF) /* \_SB_.PIRF */
                Return (BUFA) /* \_SB_.BUFA */
            }

            Method (_SRS, 1, NotSerialized)  // _SRS: Set Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKF._SRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (Arg0, One, IRA)
                FindSetRightBit (IRA, Local0)
                Local0--
                PIRF = Local0
            }
        }

        Device (LNKG)
        {
            Name (_HID, EisaId ("PNP0C0F") /* PCI Interrupt Link Device */)  // _HID: Hardware ID
            Name (_UID, 0x07)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((PIRG && (PIRG != 0x1F)))
                {
                    M460 ("PLA-ASL-\\_SB.LNKG._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x0B)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.LNKG._STA = 0x9\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x09)
                }
            }

            Method (_PRS, 0, NotSerialized)  // _PRS: Possible Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKG._PRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PRS1) /* \_SB_.PRS1 */
            }

            Method (_DIS, 0, NotSerialized)  // _DIS: Disable Device
            {
                M460 ("PLA-ASL-\\_SB.LNKG._DIS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                PIRG = 0x1F
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKG._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (BUFA, One, IRQX)
                IRQX = (One << PIRG) /* \_SB_.PIRG */
                Return (BUFA) /* \_SB_.BUFA */
            }

            Method (_SRS, 1, NotSerialized)  // _SRS: Set Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKG._SRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (Arg0, One, IRA)
                FindSetRightBit (IRA, Local0)
                Local0--
                PIRG = Local0
            }
        }

        Device (LNKH)
        {
            Name (_HID, EisaId ("PNP0C0F") /* PCI Interrupt Link Device */)  // _HID: Hardware ID
            Name (_UID, 0x08)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((PIRH && (PIRH != 0x1F)))
                {
                    M460 ("PLA-ASL-\\_SB.LNKH._STA = 0xB\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x0B)
                }
                Else
                {
                    M460 ("PLA-ASL-\\_SB.LNKH._STA = 0x9\n", Zero, Zero, Zero, Zero, Zero, Zero)
                    Return (0x09)
                }
            }

            Method (_PRS, 0, NotSerialized)  // _PRS: Possible Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKH._PRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PRS1) /* \_SB_.PRS1 */
            }

            Method (_DIS, 0, NotSerialized)  // _DIS: Disable Device
            {
                M460 ("PLA-ASL-\\_SB.LNKH._DIS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                PIRH = 0x1F
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKH._CRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (BUFA, One, IRQX)
                IRQX = (One << PIRH) /* \_SB_.PIRH */
                Return (BUFA) /* \_SB_.BUFA */
            }

            Method (_SRS, 1, NotSerialized)  // _SRS: Set Resource Settings
            {
                M460 ("PLA-ASL-\\_SB.LNKH._SRS\n", Zero, Zero, Zero, Zero, Zero, Zero)
                CreateWordField (Arg0, One, IRA)
                FindSetRightBit (IRA, Local0)
                Local0--
                PIRH = Local0
            }
        }

        Method (GSMI, 1, NotSerialized)
        {
            APMD = Arg0
            APMC = 0xE4
            Sleep (0x02)
        }

        Method (S80H, 1, NotSerialized)
        {
            P80H = Arg0
        }

        Method (BSMI, 1, NotSerialized)
        {
            APMD = Arg0
            APMC = 0xBE
            Sleep (One)
        }

        Device (ACAD)
        {
            Name (_HID, "ACPI0003" /* Power Source Device */)  // _HID: Hardware ID
            Name (_PCL, Package (0x01)  // _PCL: Power Consumer List
            {
                _SB, 
            })
            Name (XX00, Buffer (0x03){})
            Name (ACDC, 0xFF)
            Method (_PSR, 0, NotSerialized)  // _PSR: Power Source
            {
                M460 ("PLA-ASL-\\_SB.ACAD._PSR Start\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Local0 = One
                If (^^PCI0.LPC0.ECOK ())
                {
                    If (!Acquire (^^PCI0.LPC0.EC0.Z009, 0x012C))
                    {
                        Local0 = ^^PCI0.LPC0.EC0.ACIN /* \_SB_.PCI0.LPC0.EC0_.ACIN */
                        CreateWordField (XX00, Zero, SSZE)
                        CreateByteField (XX00, 0x02, ACST)
                        SSZE = 0x03
                        If ((Local0 != ACDC))
                        {
                            If (Local0)
                            {
                                P80H = 0xECAC
                                If (CondRefOf (AFN4))
                                {
                                    M460 ("PLA-ASL-\\_SB.ACAD._PSR call AFN4(0x1)\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                    AFN4 (One)
                                }

                                ACST = Zero
                            }
                            Else
                            {
                                P80H = 0xECDC
                                If (CondRefOf (AFN4))
                                {
                                    M460 ("PLA-ASL-\\_SB.ACAD._PSR call AFN4(0x2)\n", Zero, Zero, Zero, Zero, Zero, Zero)
                                    AFN4 (0x02)
                                }

                                ACST = One
                            }

                            M460 ("PLA-ASL-\\_SB.ACAD._PSR call \\_SB.ALIB(1, 0x%X)\n", XX00, Zero, Zero, Zero, Zero, Zero)
                            ALIB (One, XX00)
                            ACDC = Local0
                        }

                        Release (^^PCI0.LPC0.EC0.Z009)
                    }
                }

                M460 ("PLA-ASL-\\_SB.ACAD._PSR End Return 0x%X\n", Local0, Zero, Zero, Zero, Zero, Zero)
                Return (Local0)
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                M460 ("PLA-ASL-\\_SB.ACAD._STA = 0xF\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (0x0F)
            }
        }

        Device (BATT)
        {
            Name (_HID, EisaId ("PNP0C0A") /* Control Method Battery */)  // _HID: Hardware ID
            Name (_UID, One)  // _UID: Unique ID
            Name (_PCL, Package (0x01)  // _PCL: Power Consumer List
            {
                _SB, 
            })
            Name (BPK1, Package (0x15)
            {
                One, 
                Zero, 
                0xFFFFFFFF, 
                0xFFFFFFFF, 
                One, 
                0xFFFFFFFF, 
                Zero, 
                Zero, 
                0x64, 
                0x00017318, 
                Zero, 
                Zero, 
                Zero, 
                Zero, 
                0xFFFFFFFF, 
                0xFFFFFFFF, 
                "BASE-BAT", 
                "123456", 
                "LION", 
                "TIMI", 
                Zero
            })
            Method (_BTP, 1, NotSerialized)  // _BTP: Battery Trip Point
            {
                M460 ("PLA-ASL-\\_SB.BATT._BTP Arg0 = 0x%X\n", ToInteger (Arg0), Zero, Zero, Zero, Zero, Zero)
                If (^^PCI0.LPC0.ECOK ())
                {
                    If (!Acquire (^^PCI0.LPC0.EC0.Z009, 0x012C))
                    {
                        If (Arg0)
                        {
                            Local1 = Arg0
                            Divide (Local1, 0x0A, Local0, Local1)
                            ^^PCI0.LPC0.EC0.BTTP = Local1
                        }

                        Release (^^PCI0.LPC0.EC0.Z009)
                    }
                }
            }

            Name (PKG1, Package (0x04)
            {
                Ones, 
                Ones, 
                Ones, 
                Ones
            })
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (^^PCI0.LPC0.ECOK ())
                {
                    If (!Acquire (^^PCI0.LPC0.EC0.Z009, 0x012C))
                    {
                        Local0 = ^^PCI0.LPC0.EC0.BTIN /* \_SB_.PCI0.LPC0.EC0_.BTIN */
                        Release (^^PCI0.LPC0.EC0.Z009)
                        If ((Local0 & One))
                        {
                            M460 ("PLA-ASL-\\_SB.BATT._STA = 0x1F\n", Zero, Zero, Zero, Zero, Zero, Zero)
                            Return (0x1F)
                        }
                        Else
                        {
                            M460 ("PLA-ASL-\\_SB.BATT._STA = 0x0F\n", Zero, Zero, Zero, Zero, Zero, Zero)
                            Return (0x0F)
                        }
                    }
                }

                M460 ("PLA-ASL-\\_SB.BATT._STA 1 = 0x0F\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (0x0F)
            }

            Method (_BIX, 0, NotSerialized)  // _BIX: Battery Information Extended
            {
                M460 ("PLA-ASL-\\_SB.BATT._BIX Start\n", Zero, Zero, Zero, Zero, Zero, Zero)
                If (^^PCI0.LPC0.ECOK ())
                {
                    If (!Acquire (^^PCI0.LPC0.EC0.Z009, 0x012C))
                    {
                        If (((^^PCI0.LPC0.EC0.BTDV && ^^PCI0.LPC0.EC0.BTFC) && ^^PCI0.LPC0.EC0.BTDC))
                        {
                            BPK1 [One] = One
                            BPK1 [0x02] = ^^PCI0.LPC0.EC0.BTDC /* \_SB_.PCI0.LPC0.EC0_.BTDC */
                            BPK1 [0x03] = ^^PCI0.LPC0.EC0.BTFC /* \_SB_.PCI0.LPC0.EC0_.BTFC */
                            BPK1 [0x05] = ^^PCI0.LPC0.EC0.BTDV /* \_SB_.PCI0.LPC0.EC0_.BTDV */
                            Local0 = ^^PCI0.LPC0.EC0.BTFC /* \_SB_.PCI0.LPC0.EC0_.BTFC */
                            Local0 *= 0x0A
                            Divide (Local0, 0x64, Local1, Local2)
                            BPK1 [0x06] = Local2
                            Local0 = ^^PCI0.LPC0.EC0.BTFC /* \_SB_.PCI0.LPC0.EC0_.BTFC */
                            Local0 *= 0x02
                            Divide (Local0, 0x64, Local1, Local2)
                            BPK1 [0x07] = Local2
                            BPK1 [0x08] = ^^PCI0.LPC0.EC0.BCCT /* \_SB_.PCI0.LPC0.EC0_.BCCT */
                            BPK1 [0x09] = 0x251C
                            ToDecimalString (^^PCI0.LPC0.EC0.BTSN, Local0)
                            BPK1 [0x11] = ToBuffer (Local0)
                            Name (BMNT, Buffer (0x0A)
                            {
                                 0x00                                             // .
                            })
                            BMNT = ^^PCI0.LPC0.EC0.BTOI /* \_SB_.PCI0.LPC0.EC0_.BTOI */
                            BPK1 [0x13] = ToString (BMNT, Ones)
                        }

                        Release (^^PCI0.LPC0.EC0.Z009)
                    }
                }

                M460 ("PLA-ASL-\\_SB.BATT._BIX End 2\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (BPK1) /* \_SB_.BATT.BPK1 */
            }

            Method (_BST, 0, Serialized)  // _BST: Battery Status
            {
                M460 ("PLA-ASL-\\_SB.BATT._BST Start\n", Zero, Zero, Zero, Zero, Zero, Zero)
                If (^^PCI0.LPC0.ECOK ())
                {
                    If (!Acquire (^^PCI0.LPC0.EC0.Z009, 0x012C))
                    {
                        Switch (^^PCI0.LPC0.EC0.BTST)
                        {
                            Case (Zero)
                            {
                                Local1 = Zero
                            }
                            Case (One)
                            {
                                Local1 = One
                            }
                            Case (0x02)
                            {
                                Local1 = 0x02
                            }
                            Case (0x04)
                            {
                                Local1 = 0x04
                            }

                        }

                        PKG1 [Zero] = Local1
                        PKG1 [One] = ^^PCI0.LPC0.EC0.BTPR /* \_SB_.PCI0.LPC0.EC0_.BTPR */
                        PKG1 [0x02] = ^^PCI0.LPC0.EC0.BTRC /* \_SB_.PCI0.LPC0.EC0_.BTRC */
                        PKG1 [0x03] = ^^PCI0.LPC0.EC0.BTPV /* \_SB_.PCI0.LPC0.EC0_.BTPV */
                        Release (^^PCI0.LPC0.EC0.Z009)
                    }
                }

                M460 ("PLA-ASL-\\_SB.BATT._BST End 2\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (PKG1) /* \_SB_.BATT.PKG1 */
            }

            Name (BCTR, One)
        }

        Device (LID)
        {
            Name (_HID, EisaId ("PNP0C0D") /* Lid Device */)  // _HID: Hardware ID
            Method (_LID, 0, NotSerialized)  // _LID: Lid Status
            {
                If (^^PCI0.LPC0.ECOK ())
                {
                    Local0 = 0xFF
                    If (!Acquire (^^PCI0.LPC0.EC0.Z009, 0x012C))
                    {
                        Local0 = ^^PCI0.LPC0.EC0.LSTE /* \_SB_.PCI0.LPC0.EC0_.LSTE */
                        Release (^^PCI0.LPC0.EC0.Z009)
                    }

                    If ((Local0 == Zero))
                    {
                        M460 ("PLA-ASL-\\_SB.LID._LID Return (1)\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Return (One)
                    }
                    Else
                    {
                        M460 ("PLA-ASL-\\_SB.LID._LID Return (0)\n", Zero, Zero, Zero, Zero, Zero, Zero)
                        Return (Zero)
                    }
                }

                M460 ("PLA-ASL-\\_SB.LID._LID Return 1 (1)\n", Zero, Zero, Zero, Zero, Zero, Zero)
                Return (One)
            }
        }
    }

    Name (TSOS, 0x75)
    Name (UR0I, 0x03)
    Name (UR1I, 0x0E)
    Name (UR2I, 0x05)
    Name (UR3I, 0x0F)
    Name (UR4I, 0x0D)
    Name (IC0I, 0x0A)
    Name (IC1I, 0x0B)
    Name (IC2I, 0x04)
    Name (IC3I, 0x06)
    Name (IC4I, 0x0E)
    If (CondRefOf (\_OSI))
    {
        If (_OSI ("Windows 2009"))
        {
            TSOS = 0x50
        }

        If (_OSI ("Windows 2015"))
        {
            TSOS = 0x70
        }
    }

    Scope (_SB)
    {
        OperationRegion (SMIC, SystemMemory, 0xFED80000, 0x00800000)
        Field (SMIC, ByteAcc, NoLock, Preserve)
        {
            Offset (0x36A), 
            SMIB,   8
        }

        OperationRegion (SSMI, SystemIO, SMIB, 0x02)
        Field (SSMI, AnyAcc, NoLock, Preserve)
        {
            SMIW,   16
        }

        OperationRegion (ECMC, SystemIO, 0x72, 0x02)
        Field (ECMC, AnyAcc, NoLock, Preserve)
        {
            ECMI,   8, 
            ECMD,   8
        }

        IndexField (ECMI, ECMD, ByteAcc, NoLock, Preserve)
        {
            Offset (0x08), 
            FRTB,   32
        }

        OperationRegion (FRTP, SystemMemory, FRTB, 0x0100)
        Field (FRTP, AnyAcc, NoLock, Preserve)
        {
            PEBA,   32, 
                ,   5, 
            IC0E,   1, 
            IC1E,   1, 
            IC2E,   1, 
            IC3E,   1, 
            IC4E,   1, 
            IC5E,   1, 
            UT0E,   1, 
            UT1E,   1, 
            I31E,   1, 
            I32E,   1, 
            I33E,   1, 
            UT2E,   1, 
                ,   1, 
            EMMD,   2, 
            UT4E,   1, 
            I30E,   1, 
                ,   1, 
            XHCE,   1, 
                ,   1, 
                ,   1, 
            UT3E,   1, 
            ESPI,   1, 
            EMME,   1, 
            HFPE,   1, 
            HD0E,   1, 
            HD2E,   1, 
            PCEF,   1, 
                ,   4, 
            IC0D,   1, 
            IC1D,   1, 
            IC2D,   1, 
            IC3D,   1, 
            IC4D,   1, 
            IC5D,   1, 
            UT0D,   1, 
            UT1D,   1, 
            I31D,   1, 
            I32D,   1, 
            I33D,   1, 
            UT2D,   1, 
                ,   1, 
            EHCD,   1, 
                ,   1, 
            UT4D,   1, 
            I30D,   1, 
                ,   1, 
            XHCD,   1, 
            SD_D,   1, 
                ,   1, 
            UT3D,   1, 
                ,   1, 
            EMD3,   1, 
                ,   1, 
            US4D,   1, 
            S03D,   1, 
            UT0O,   1, 
            UT1O,   1, 
            UT2O,   1, 
            UT3O,   1, 
            Offset (0x1C), 
            I30M,   1, 
            I31M,   1, 
            I32M,   1, 
            I33M,   1, 
            Offset (0x2D), 
            UT0I,   1, 
            UT1I,   1, 
            UT2I,   1, 
            UT3I,   1, 
            UT4I,   1, 
            Offset (0x2E), 
            UL0I,   1, 
            UL1I,   1, 
            UL2I,   1, 
            UL3I,   1
        }

        OperationRegion (FCFG, SystemMemory, PEBA, 0x01000000)
        Field (FCFG, DWordAcc, NoLock, Preserve)
        {
            Offset (0xA3078), 
                ,   2, 
            LDQ0,   1, 
            Offset (0xA30CB), 
                ,   7, 
            AUSS,   1
        }

        OperationRegion (IOMX, SystemMemory, 0xFED80D00, 0x0100)
        Field (IOMX, AnyAcc, NoLock, Preserve)
        {
            Offset (0x15), 
            IM15,   8, 
            IM16,   8, 
            Offset (0x1F), 
            IM1F,   8, 
            IM20,   8, 
            Offset (0x44), 
            IM44,   8, 
            Offset (0x46), 
            IM46,   8, 
            Offset (0x4A), 
            IM4A,   8, 
            IM4B,   8, 
            Offset (0x57), 
            IM57,   8, 
            IM58,   8, 
            Offset (0x68), 
            IM68,   8, 
            IM69,   8, 
            IM6A,   8, 
            IM6B,   8, 
            Offset (0x6D), 
            IM6D,   8
        }

        OperationRegion (FACR, SystemMemory, 0xFED81E00, 0x0100)
        Field (FACR, AnyAcc, NoLock, Preserve)
        {
            Offset (0x80), 
                ,   28, 
            RD28,   1, 
                ,   1, 
            RQTY,   1, 
            Offset (0x84), 
                ,   28, 
            SD28,   1, 
                ,   1, 
            Offset (0xA0), 
            PG1A,   1
        }

        OperationRegion (LUIE, SystemMemory, 0xFEDC0020, 0x04)
        Field (LUIE, AnyAcc, NoLock, Preserve)
        {
            IER0,   1, 
            IER1,   1, 
            IER2,   1, 
            IER3,   1, 
            UOL0,   1, 
            UOL1,   1, 
            UOL2,   1, 
            UOL3,   1, 
            WUR0,   2, 
            WUR1,   2, 
            WUR2,   2, 
            WUR3,   2
        }

        Method (FRUI, 1, Serialized)
        {
            If ((Arg0 == Zero))
            {
                Return (IUA0) /* \_SB_.IUA0 */
            }
            ElseIf ((Arg0 == One))
            {
                Return (IUA1) /* \_SB_.IUA1 */
            }
            ElseIf ((Arg0 == 0x02))
            {
                Return (IUA2) /* \_SB_.IUA2 */
            }
            ElseIf ((Arg0 == 0x03))
            {
                Return (IUA3) /* \_SB_.IUA3 */
            }
            Else
            {
                Return (0x03)
            }
        }

        Method (FUIO, 1, Serialized)
        {
            If ((IER0 == One))
            {
                If ((WUR0 == Arg0))
                {
                    Return (Zero)
                }
            }

            If ((IER1 == One))
            {
                If ((WUR1 == Arg0))
                {
                    Return (One)
                }
            }

            If ((IER2 == One))
            {
                If ((WUR2 == Arg0))
                {
                    Return (0x02)
                }
            }

            If ((IER3 == One))
            {
                If ((WUR3 == Arg0))
                {
                    Return (0x03)
                }
            }

            Return (0x0F)
        }

        Method (SRAD, 2, Serialized)
        {
            Local0 = (Arg0 << One)
            Local0 += 0xFED81E40
            OperationRegion (ADCR, SystemMemory, Local0, 0x02)
            Field (ADCR, ByteAcc, NoLock, Preserve)
            {
                ADTD,   2, 
                ADPS,   1, 
                ADPD,   1, 
                ADSO,   1, 
                ADSC,   1, 
                ADSR,   1, 
                ADIS,   1, 
                ADDS,   3
            }

            ADIS = One
            ADSR = Zero
            Stall (Arg1)
            ADSR = One
            ADIS = Zero
            Stall (Arg1)
        }

        Method (DSAD, 2, Serialized)
        {
            Local0 = (Arg0 << One)
            Local0 += 0xFED81E40
            OperationRegion (ADCR, SystemMemory, Local0, 0x02)
            Field (ADCR, ByteAcc, NoLock, Preserve)
            {
                ADTD,   2, 
                ADPS,   1, 
                ADPD,   1, 
                ADSO,   1, 
                ADSC,   1, 
                ADSR,   1, 
                ADIS,   1, 
                ADDS,   3
            }

            If ((Arg1 != ADTD))
            {
                If ((Arg1 == Zero))
                {
                    ADTD = Zero
                    ADPD = One
                    Local0 = ADDS /* \_SB_.DSAD.ADDS */
                    While ((Local0 != 0x07))
                    {
                        Local0 = ADDS /* \_SB_.DSAD.ADDS */
                    }
                }

                If ((Arg1 == 0x03))
                {
                    ADPD = Zero
                    Local0 = ADDS /* \_SB_.DSAD.ADDS */
                    While ((Local0 != Zero))
                    {
                        Local0 = ADDS /* \_SB_.DSAD.ADDS */
                    }

                    ADTD = 0x03
                }
            }
        }

        Method (HSAD, 2, Serialized)
        {
            Local3 = (One << Arg0)
            Local0 = (Arg0 << One)
            Local0 += 0xFED81E40
            OperationRegion (ADCR, SystemMemory, Local0, 0x02)
            Field (ADCR, ByteAcc, NoLock, Preserve)
            {
                ADTD,   2, 
                ADPS,   1, 
                ADPD,   1, 
                ADSO,   1, 
                ADSC,   1, 
                ADSR,   1, 
                ADIS,   1, 
                ADDS,   3
            }

            If ((Arg1 != ADTD))
            {
                If ((Arg1 == Zero))
                {
                    PG1A = One
                    ADTD = Zero
                    ADPD = One
                    Local0 = ADDS /* \_SB_.HSAD.ADDS */
                    While ((Local0 != 0x07))
                    {
                        Local0 = ADDS /* \_SB_.HSAD.ADDS */
                    }

                    RQTY = One
                    RD28 = One
                    Local0 = SD28 /* \_SB_.SD28 */
                    While (!Local0)
                    {
                        Local0 = SD28 /* \_SB_.SD28 */
                    }
                }

                If ((Arg1 == 0x03))
                {
                    RQTY = Zero
                    RD28 = One
                    Local0 = SD28 /* \_SB_.SD28 */
                    While (Local0)
                    {
                        Local0 = SD28 /* \_SB_.SD28 */
                    }

                    ADPD = Zero
                    Local0 = ADDS /* \_SB_.HSAD.ADDS */
                    While ((Local0 != Zero))
                    {
                        Local0 = ADDS /* \_SB_.HSAD.ADDS */
                    }

                    ADTD = 0x03
                    PG1A = Zero
                }
            }
        }

        OperationRegion (FPIC, SystemIO, 0x0C00, 0x02)
        Field (FPIC, AnyAcc, NoLock, Preserve)
        {
            FPII,   8, 
            FPID,   8
        }

        IndexField (FPII, FPID, ByteAcc, NoLock, Preserve)
        {
            Offset (0xF4), 
            IUA0,   8, 
            IUA1,   8, 
            IIF6,   8, 
            IIF7,   8, 
            IUA2,   8, 
            IUA3,   8
        }

        Device (HFP1)
        {
            Name (_HID, "AMDI0060")  // _HID: Hardware ID
            Name (_UID, Zero)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (HFPE)
                {
                    Return (0x0F)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    Memory32Fixed (ReadWrite,
                        0xFEC11000,         // Address Base
                        0x00000100,         // Address Length
                        )
                })
                Return (RBUF) /* \_SB_.HFP1._CRS.RBUF */
            }
        }

        Device (HID0)
        {
            Name (_HID, "AMDI0063")  // _HID: Hardware ID
            Name (_UID, Zero)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (HD0E)
                {
                    Return (0x0F)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    Memory32Fixed (ReadWrite,
                        0xFEC13000,         // Address Base
                        0x00000200,         // Address Length
                        )
                    GpioInt (Edge, ActiveHigh, SharedAndWake, PullNone, 0x0000,
                        "\\_SB.GPIO", 0x00, ResourceConsumer, ,
                        )
                        {   // Pin list
                            0x00AB
                        }
                })
                Return (RBUF) /* \_SB_.HID0._CRS.RBUF */
            }
        }

        Device (HID2)
        {
            Name (_HID, "AMDI0063")  // _HID: Hardware ID
            Name (_UID, 0x02)  // _UID: Unique ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (HD2E)
                {
                    Return (0x0F)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    Memory32Fixed (ReadWrite,
                        0xFEC12000,         // Address Base
                        0x00000200,         // Address Length
                        )
                    GpioInt (Edge, ActiveHigh, SharedAndWake, PullNone, 0x0000,
                        "\\_SB.GPIO", 0x00, ResourceConsumer, ,
                        )
                        {   // Pin list
                            0x00AB
                        }
                })
                Return (RBUF) /* \_SB_.HID2._CRS.RBUF */
            }
        }

        Device (GPIO)
        {
            Name (_HID, "AMDI0030")  // _HID: Hardware ID
            Name (_CID, "AMDI0030")  // _CID: Compatible ID
            Name (_UID, Zero)  // _UID: Unique ID
            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    Interrupt (ResourceConsumer, Level, ActiveLow, Shared, ,, )
                    {
                        0x00000007,
                    }
                    Memory32Fixed (ReadWrite,
                        0xFED81500,         // Address Base
                        0x00000400,         // Address Length
                        )
                })
                Return (RBUF) /* \_SB_.GPIO._CRS.RBUF */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    Return (0x0F)
                }
                Else
                {
                    Return (Zero)
                }
            }
        }

        Device (PPKG)
        {
            Name (_HID, "AMDI0052")  // _HID: Hardware ID
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Return (0x0F)
            }
        }

        Device (FUR0)
        {
            Method (_HID, 0, Serialized)  // _HID: Hardware ID
            {
                If ((UT0O == One))
                {
                    Return ("AMDI0029")
                }

                Return ("AMDI0020")
            }

            Name (_UID, Zero)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    Interrupt (ResourceConsumer, Edge, ActiveHigh, Exclusive, ,, _Y08)
                    {
                        0x00000003,
                    }
                    Memory32Fixed (ReadWrite,
                        0xFEDC9000,         // Address Base
                        0x00001000,         // Address Length
                        )
                    Memory32Fixed (ReadWrite,
                        0xFEDC7000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, \_SB.FUR0._CRS._Y08._INT, IRQW)  // _INT: Interrupts
                IRQW = IUA0 /* \_SB_.IUA0 */
                Return (BUF0) /* \_SB_.FUR0._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                Local1 = FUIO (Zero)
                If ((TSOS >= 0x70))
                {
                    If ((UT0E == One))
                    {
                        If ((Local1 == 0x0F))
                        {
                            Local0 = 0x0F
                        }
                    }
                }

                If ((UT0I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((UT0D && UT0E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((UT0D && UT0E))
                {
                    DSAD (0x0B, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((UT0D && UT0E))
                {
                    DSAD (0x0B, 0x03)
                }
            }
        }

        Device (FUR1)
        {
            Method (_HID, 0, Serialized)  // _HID: Hardware ID
            {
                If ((UT1O == One))
                {
                    Return ("AMDI0029")
                }

                Return ("AMDI0020")
            }

            Name (_UID, One)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    Interrupt (ResourceConsumer, Edge, ActiveHigh, Exclusive, ,, _Y09)
                    {
                        0x0000000E,
                    }
                    Memory32Fixed (ReadWrite,
                        0xFEDCA000,         // Address Base
                        0x00001000,         // Address Length
                        )
                    Memory32Fixed (ReadWrite,
                        0xFEDC8000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, \_SB.FUR1._CRS._Y09._INT, IRQW)  // _INT: Interrupts
                IRQW = IUA1 /* \_SB_.IUA1 */
                Return (BUF0) /* \_SB_.FUR1._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                Local1 = FUIO (One)
                If ((TSOS >= 0x70))
                {
                    If ((UT1E == One))
                    {
                        If ((Local1 == 0x0F))
                        {
                            Local0 = 0x0F
                        }
                    }
                }

                If ((UT1I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((UT1D && UT1E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((UT1D && UT1E))
                {
                    DSAD (0x0C, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((UT1D && UT1E))
                {
                    DSAD (0x0C, 0x03)
                }
            }
        }

        Device (FUR2)
        {
            Method (_HID, 0, Serialized)  // _HID: Hardware ID
            {
                If ((UT2O == One))
                {
                    Return ("AMDI0029")
                }

                Return ("AMDI0020")
            }

            Name (_UID, 0x02)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    Interrupt (ResourceConsumer, Edge, ActiveHigh, Exclusive, ,, _Y0A)
                    {
                        0x00000005,
                    }
                    Memory32Fixed (ReadWrite,
                        0xFEDCE000,         // Address Base
                        0x00001000,         // Address Length
                        )
                    Memory32Fixed (ReadWrite,
                        0xFEDCC000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, \_SB.FUR2._CRS._Y0A._INT, IRQW)  // _INT: Interrupts
                IRQW = IUA2 /* \_SB_.IUA2 */
                Return (BUF0) /* \_SB_.FUR2._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                Local1 = FUIO (0x02)
                If ((TSOS >= 0x70))
                {
                    If ((UT2E == One))
                    {
                        If ((Local1 == 0x0F))
                        {
                            Local0 = 0x0F
                        }
                    }
                }

                If ((UT2I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((UT2D && UT2E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((UT2D && UT2E))
                {
                    DSAD (0x10, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((UT2D && UT2E))
                {
                    DSAD (0x10, 0x03)
                }
            }
        }

        Device (FUR3)
        {
            Method (_HID, 0, Serialized)  // _HID: Hardware ID
            {
                If ((UT3O == One))
                {
                    Return ("AMDI0029")
                }

                Return ("AMDI0020")
            }

            Name (_UID, 0x03)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    Interrupt (ResourceConsumer, Edge, ActiveHigh, Exclusive, ,, _Y0B)
                    {
                        0x0000000F,
                    }
                    Memory32Fixed (ReadWrite,
                        0xFEDCF000,         // Address Base
                        0x00001000,         // Address Length
                        )
                    Memory32Fixed (ReadWrite,
                        0xFEDCD000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, \_SB.FUR3._CRS._Y0B._INT, IRQW)  // _INT: Interrupts
                IRQW = IUA3 /* \_SB_.IUA3 */
                Return (BUF0) /* \_SB_.FUR3._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                Local1 = FUIO (0x03)
                If ((TSOS >= 0x70))
                {
                    If ((UT3E == One))
                    {
                        If ((Local1 == 0x0F))
                        {
                            Local0 = 0x0F
                        }
                    }
                }

                If ((UT3I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((UT3D && UT3E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((UT3D && UT3E))
                {
                    DSAD (0x1A, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((UT3D && UT3E))
                {
                    DSAD (0x1A, 0x03)
                }
            }
        }

        Device (FUR4)
        {
            Name (_HID, "AMDI0020")  // _HID: Hardware ID
            Name (_UID, 0x04)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    Interrupt (ResourceConsumer, Edge, ActiveHigh, Exclusive, ,, _Y0C)
                    {
                        0x00000010,
                    }
                    Memory32Fixed (ReadWrite,
                        0xFEDD1000,         // Address Base
                        0x00001000,         // Address Length
                        )
                    Memory32Fixed (ReadWrite,
                        0xFEDD0000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateByteField (BUF0, \_SB.FUR4._CRS._Y0C._INT, IRQB)  // _INT: Interrupts
                IRQB = IIF7 /* \_SB_.IIF7 */
                Return (BUF0) /* \_SB_.FUR4._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                If ((TSOS >= 0x70))
                {
                    If ((UT4E == One))
                    {
                        Local0 = 0x0F
                    }
                }

                If ((UT4I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((UT4D && UT4E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((UT4D && UT4E))
                {
                    DSAD (0x14, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((UT4D && UT4E))
                {
                    DSAD (0x14, 0x03)
                }
            }
        }

        Device (I2CA)
        {
            Name (_HID, "AMDI0010")  // _HID: Hardware ID
            Name (_UID, Zero)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IRQ (Edge, ActiveHigh, Exclusive, )
                        {10}
                    Memory32Fixed (ReadWrite,
                        0xFEDC2000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, One, IRQW)
                IRQW = (One << (IC0I & 0x0F))
                Return (BUF0) /* \_SB_.I2CA._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    If ((IC0E == One))
                    {
                        Return (0x0F)
                    }

                    Return (Zero)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                If ((Arg0 == ToUUID ("d93e4d1c-58bb-493c-a06a-605a717f9e2e") /* Unknown UUID */))
                {
                    Switch (ToInteger (Arg2))
                    {
                        Case (Zero)
                        {
                            Return (Buffer (One)
                            {
                                 0x03                                             // .
                            })
                        }
                        Case (One)
                        {
                            Return (Buffer (0x04)
                            {
                                 0xDD, 0x00, 0x66, 0x00                           // ..f.
                            })
                        }

                    }
                }
                Else
                {
                    Return (Buffer (One)
                    {
                         0x00                                             // .
                    })
                }
            }

            Method (RSET, 0, NotSerialized)
            {
                SRAD (0x05, 0xC8)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((IC0D && IC0E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((IC0D && IC0E))
                {
                    DSAD (0x05, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((IC0D && IC0E))
                {
                    DSAD (0x05, 0x03)
                }
            }
        }

        Device (I2CB)
        {
            Name (_HID, "AMDI0010")  // _HID: Hardware ID
            Name (_UID, One)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IRQ (Edge, ActiveHigh, Exclusive, )
                        {11}
                    Memory32Fixed (ReadWrite,
                        0xFEDC3000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, One, IRQW)
                IRQW = (One << (IC1I & 0x0F))
                Return (BUF0) /* \_SB_.I2CB._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    If ((IC1E == One))
                    {
                        Return (0x0F)
                    }

                    Return (Zero)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                If ((Arg0 == ToUUID ("d93e4d1c-58bb-493c-a06a-605a717f9e2e") /* Unknown UUID */))
                {
                    Switch (ToInteger (Arg2))
                    {
                        Case (Zero)
                        {
                            Return (Buffer (One)
                            {
                                 0x03                                             // .
                            })
                        }
                        Case (One)
                        {
                            Return (Buffer (0x04)
                            {
                                 0xE5, 0x00, 0x6A, 0x00                           // ..j.
                            })
                        }

                    }
                }
                Else
                {
                    Return (Buffer (One)
                    {
                         0x00                                             // .
                    })
                }
            }

            Method (RSET, 0, NotSerialized)
            {
                SRAD (0x06, 0xC8)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((IC1D && IC1E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((IC1D && IC1E))
                {
                    DSAD (0x06, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((IC1D && IC1E))
                {
                    DSAD (0x06, 0x03)
                }
            }
        }

        Device (I2CC)
        {
            Name (_HID, "AMDI0010")  // _HID: Hardware ID
            Name (_UID, 0x02)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IRQ (Edge, ActiveHigh, Exclusive, )
                        {4}
                    Memory32Fixed (ReadWrite,
                        0xFEDC4000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, One, IRQW)
                IRQW = (One << (IC2I & 0x0F))
                Return (BUF0) /* \_SB_.I2CC._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    If ((IC2E == One))
                    {
                        Return (0x0F)
                    }

                    Return (Zero)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                If ((Arg0 == ToUUID ("d93e4d1c-58bb-493c-a06a-605a717f9e2e") /* Unknown UUID */))
                {
                    Switch (ToInteger (Arg2))
                    {
                        Case (Zero)
                        {
                            Return (Buffer (One)
                            {
                                 0x03                                             // .
                            })
                        }
                        Case (One)
                        {
                            Return (Buffer (0x04)
                            {
                                 0xE5, 0x00, 0x6A, 0x00                           // ..j.
                            })
                        }

                    }
                }
                Else
                {
                    Return (Buffer (One)
                    {
                         0x00                                             // .
                    })
                }
            }

            Method (RSET, 0, NotSerialized)
            {
                SRAD (0x07, 0xC8)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((IC2D && IC2E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((IC2D && IC2E))
                {
                    DSAD (0x07, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((IC2D && IC2E))
                {
                    DSAD (0x07, 0x03)
                }
            }
        }

        Device (I2CD)
        {
            Name (_HID, "AMDI0010")  // _HID: Hardware ID
            Name (_UID, 0x03)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IRQ (Edge, ActiveHigh, Exclusive, )
                        {6}
                    Memory32Fixed (ReadWrite,
                        0xFEDC5000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, One, IRQW)
                IRQW = (One << (IC3I & 0x0F))
                Return (BUF0) /* \_SB_.I2CD._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    If ((IC3E == One))
                    {
                        Return (0x0F)
                    }

                    Return (Zero)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                If ((Arg0 == ToUUID ("d93e4d1c-58bb-493c-a06a-605a717f9e2e") /* Unknown UUID */))
                {
                    Switch (ToInteger (Arg2))
                    {
                        Case (Zero)
                        {
                            Return (Buffer (One)
                            {
                                 0x03                                             // .
                            })
                        }
                        Case (One)
                        {
                            Return (Buffer (0x04)
                            {
                                 0xDD, 0x00, 0x66, 0x00                           // ..f.
                            })
                        }

                    }
                }
                Else
                {
                    Return (Buffer (One)
                    {
                         0x00                                             // .
                    })
                }
            }

            Method (RSET, 0, NotSerialized)
            {
                SRAD (0x08, 0xC8)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((IC3D && IC3E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((IC3D && IC3E))
                {
                    DSAD (0x08, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((IC3D && IC3E))
                {
                    DSAD (0x08, 0x03)
                }
            }
        }

        Name (I3ID, "AMDI0015")
        Name (I2ID, "AMDI0016")
        Device (I3CA)
        {
            Method (_HID, 0, Serialized)  // _HID: Hardware ID
            {
                If ((I30M == Zero))
                {
                    Return (I3ID) /* \_SB_.I3ID */
                }
                Else
                {
                    Return (I2ID) /* \_SB_.I2ID */
                }
            }

            Name (_UID, Zero)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IRQ (Edge, ActiveHigh, Exclusive, )
                        {10}
                    Memory32Fixed (ReadWrite,
                        0xFEDD2000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, One, IRQW)
                IRQW = (One << (IC0I & 0x0F))
                Return (BUF0) /* \_SB_.I3CA._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    If ((I30E == One))
                    {
                        Return (0x0F)
                    }

                    Return (Zero)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (RSET, 0, NotSerialized)
            {
                SRAD (0x15, 0xC8)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((I30D && I30E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((I30D && I30E))
                {
                    DSAD (0x15, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((I30D && I30E))
                {
                    DSAD (0x15, 0x03)
                }
            }
        }

        Device (I3CB)
        {
            Method (_HID, 0, Serialized)  // _HID: Hardware ID
            {
                If ((I31M == Zero))
                {
                    Return (I3ID) /* \_SB_.I3ID */
                }
                Else
                {
                    Return (I2ID) /* \_SB_.I2ID */
                }
            }

            Name (_UID, One)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IRQ (Edge, ActiveHigh, Exclusive, )
                        {11}
                    Memory32Fixed (ReadWrite,
                        0xFEDD3000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, One, IRQW)
                IRQW = (One << (IC1I & 0x0F))
                Return (BUF0) /* \_SB_.I3CB._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    If ((I31E == One))
                    {
                        Return (0x0F)
                    }

                    Return (Zero)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (RSET, 0, NotSerialized)
            {
                SRAD (0x0D, 0xC8)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((I31D && I31E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((I31D && I31E))
                {
                    DSAD (0x0D, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((I31D && I31E))
                {
                    DSAD (0x0D, 0x03)
                }
            }
        }

        Device (I3CC)
        {
            Method (_HID, 0, Serialized)  // _HID: Hardware ID
            {
                If ((I32M == Zero))
                {
                    Return (I3ID) /* \_SB_.I3ID */
                }
                Else
                {
                    Return (I2ID) /* \_SB_.I2ID */
                }
            }

            Name (_UID, 0x02)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IRQ (Edge, ActiveHigh, Exclusive, )
                        {4}
                    Memory32Fixed (ReadWrite,
                        0xFEDD4000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, One, IRQW)
                IRQW = (One << (IC2I & 0x0F))
                Return (BUF0) /* \_SB_.I3CC._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    If ((I32E == One))
                    {
                        Return (0x0F)
                    }

                    Return (Zero)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (RSET, 0, NotSerialized)
            {
                SRAD (0x0E, 0xC8)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((I32D && I32E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((I32D && I32E))
                {
                    DSAD (0x0E, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((I32D && I32E))
                {
                    DSAD (0x0E, 0x03)
                }
            }
        }

        Device (I3CD)
        {
            Method (_HID, 0, Serialized)  // _HID: Hardware ID
            {
                If ((I33M == Zero))
                {
                    Return (I3ID) /* \_SB_.I3ID */
                }
                Else
                {
                    Return (I2ID) /* \_SB_.I2ID */
                }
            }

            Name (_UID, 0x03)  // _UID: Unique ID
            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IRQ (Edge, ActiveHigh, Exclusive, )
                        {6}
                    Memory32Fixed (ReadWrite,
                        0xFEDD6000,         // Address Base
                        0x00001000,         // Address Length
                        )
                })
                CreateWordField (BUF0, One, IRQW)
                IRQW = (One << (IC3I & 0x0F))
                Return (BUF0) /* \_SB_.I3CD._CRS.BUF0 */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If ((TSOS >= 0x70))
                {
                    If ((I33E == One))
                    {
                        Return (0x0F)
                    }

                    Return (Zero)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (RSET, 0, NotSerialized)
            {
                SRAD (0x0F, 0xC8)
            }

            Method (_S0W, 0, NotSerialized)  // _S0W: S0 Device Wake State
            {
                If ((I33D && I33E))
                {
                    Return (0x04)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
                If ((I33D && I33E))
                {
                    DSAD (0x0F, Zero)
                }
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
                If ((I33D && I33E))
                {
                    DSAD (0x0F, 0x03)
                }
            }
        }
    }

    Scope (_SB.PCI0)
    {
        Device (UAR1)
        {
            Name (_HID, EisaId ("PNP0500") /* Standard PC COM Serial Port */)  // _HID: Hardware ID
            Name (_UID, One)  // _UID: Unique ID
            Name (_DDN, "COM1")  // _DDN: DOS Device Name
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                Local1 = FUIO (Zero)
                If ((Local1 != 0x0F))
                {
                    Local0 = 0x0F
                }

                If ((UL0I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IO (Decode16,
                        0x02E8,             // Range Minimum
                        0x02E8,             // Range Maximum
                        0x01,               // Alignment
                        0x08,               // Length
                        _Y0D)
                    IRQNoFlags (_Y0E)
                        {3}
                })
                CreateByteField (BUF0, \_SB.PCI0.UAR1._CRS._Y0D._MIN, IOLO)  // _MIN: Minimum Base Address
                CreateByteField (BUF0, 0x03, IOHI)
                CreateByteField (BUF0, \_SB.PCI0.UAR1._CRS._Y0D._MAX, IORL)  // _MAX: Maximum Base Address
                CreateByteField (BUF0, 0x05, IORH)
                CreateWordField (BUF0, \_SB.PCI0.UAR1._CRS._Y0E._INT, IRQL)  // _INT: Interrupts
                Local0 = FUIO (Zero)
                Switch (ToInteger (Local0))
                {
                    Case (Zero)
                    {
                        IOLO = 0xE8
                        IOHI = 0x02
                        IORL = 0xE8
                        IORH = 0x02
                    }
                    Case (One)
                    {
                        IOLO = 0xF8
                        IOHI = 0x02
                        IORL = 0xF8
                        IORH = 0x02
                    }
                    Case (0x02)
                    {
                        IOLO = 0xE8
                        IOHI = 0x03
                        IORL = 0xE8
                        IORH = 0x03
                    }
                    Case (0x03)
                    {
                        IOLO = 0xF8
                        IOHI = 0x03
                        IORL = 0xF8
                        IORH = 0x03
                    }

                }

                IRQL = (One << (FRUI (Zero) & 0x0F))
                Return (BUF0) /* \_SB_.PCI0.UAR1._CRS.BUF0 */
            }
        }

        Device (UAR2)
        {
            Name (_HID, EisaId ("PNP0500") /* Standard PC COM Serial Port */)  // _HID: Hardware ID
            Name (_UID, 0x02)  // _UID: Unique ID
            Name (_DDN, "COM2")  // _DDN: DOS Device Name
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                Local1 = FUIO (One)
                If ((Local1 != 0x0F))
                {
                    Local0 = 0x0F
                }

                If ((UL1I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IO (Decode16,
                        0x02F8,             // Range Minimum
                        0x02F8,             // Range Maximum
                        0x01,               // Alignment
                        0x08,               // Length
                        _Y0F)
                    IRQNoFlags (_Y10)
                        {4}
                })
                CreateByteField (BUF0, \_SB.PCI0.UAR2._CRS._Y0F._MIN, IOLO)  // _MIN: Minimum Base Address
                CreateByteField (BUF0, 0x03, IOHI)
                CreateByteField (BUF0, \_SB.PCI0.UAR2._CRS._Y0F._MAX, IORL)  // _MAX: Maximum Base Address
                CreateByteField (BUF0, 0x05, IORH)
                CreateWordField (BUF0, \_SB.PCI0.UAR2._CRS._Y10._INT, IRQL)  // _INT: Interrupts
                Local0 = FUIO (One)
                Switch (ToInteger (Local0))
                {
                    Case (Zero)
                    {
                        IOLO = 0xE8
                        IOHI = 0x02
                        IORL = 0xE8
                        IORH = 0x02
                    }
                    Case (One)
                    {
                        IOLO = 0xF8
                        IOHI = 0x02
                        IORL = 0xF8
                        IORH = 0x02
                    }
                    Case (0x02)
                    {
                        IOLO = 0xE8
                        IOHI = 0x03
                        IORL = 0xE8
                        IORH = 0x03
                    }
                    Case (0x03)
                    {
                        IOLO = 0xF8
                        IOHI = 0x03
                        IORL = 0xF8
                        IORH = 0x03
                    }

                }

                IRQL = (One << (FRUI (One) & 0x0F))
                Return (BUF0) /* \_SB_.PCI0.UAR2._CRS.BUF0 */
            }
        }

        Device (UAR3)
        {
            Name (_HID, EisaId ("PNP0500") /* Standard PC COM Serial Port */)  // _HID: Hardware ID
            Name (_UID, 0x03)  // _UID: Unique ID
            Name (_DDN, "COM3")  // _DDN: DOS Device Name
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                Local1 = FUIO (0x02)
                If ((Local1 != 0x0F))
                {
                    Local0 = 0x0F
                }

                If ((UL2I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IO (Decode16,
                        0x03E8,             // Range Minimum
                        0x03E8,             // Range Maximum
                        0x01,               // Alignment
                        0x08,               // Length
                        _Y11)
                    IRQNoFlags (_Y12)
                        {3}
                })
                CreateByteField (BUF0, \_SB.PCI0.UAR3._CRS._Y11._MIN, IOLO)  // _MIN: Minimum Base Address
                CreateByteField (BUF0, 0x03, IOHI)
                CreateByteField (BUF0, \_SB.PCI0.UAR3._CRS._Y11._MAX, IORL)  // _MAX: Maximum Base Address
                CreateByteField (BUF0, 0x05, IORH)
                CreateWordField (BUF0, \_SB.PCI0.UAR3._CRS._Y12._INT, IRQL)  // _INT: Interrupts
                Local0 = FUIO (0x02)
                Switch (ToInteger (Local0))
                {
                    Case (Zero)
                    {
                        IOLO = 0xE8
                        IOHI = 0x02
                        IORL = 0xE8
                        IORH = 0x02
                    }
                    Case (One)
                    {
                        IOLO = 0xF8
                        IOHI = 0x02
                        IORL = 0xF8
                        IORH = 0x02
                    }
                    Case (0x02)
                    {
                        IOLO = 0xE8
                        IOHI = 0x03
                        IORL = 0xE8
                        IORH = 0x03
                    }
                    Case (0x03)
                    {
                        IOLO = 0xF8
                        IOHI = 0x03
                        IORL = 0xF8
                        IORH = 0x03
                    }

                }

                IRQL = (One << (FRUI (0x02) & 0x0F))
                Return (BUF0) /* \_SB_.PCI0.UAR3._CRS.BUF0 */
            }
        }

        Device (UAR4)
        {
            Name (_HID, EisaId ("PNP0500") /* Standard PC COM Serial Port */)  // _HID: Hardware ID
            Name (_UID, 0x04)  // _UID: Unique ID
            Name (_DDN, "COM4")  // _DDN: DOS Device Name
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Local0 = Zero
                Local1 = FUIO (0x03)
                If ((Local1 != 0x0F))
                {
                    Local0 = 0x0F
                }

                If ((UL3I == One))
                {
                    Local0 = Zero
                }

                Return (Local0)
            }

            Method (_CRS, 0, Serialized)  // _CRS: Current Resource Settings
            {
                Name (BUF0, ResourceTemplate ()
                {
                    IO (Decode16,
                        0x03F8,             // Range Minimum
                        0x03F8,             // Range Maximum
                        0x01,               // Alignment
                        0x08,               // Length
                        _Y13)
                    IRQNoFlags (_Y14)
                        {4}
                })
                CreateByteField (BUF0, \_SB.PCI0.UAR4._CRS._Y13._MIN, IOLO)  // _MIN: Minimum Base Address
                CreateByteField (BUF0, 0x03, IOHI)
                CreateByteField (BUF0, \_SB.PCI0.UAR4._CRS._Y13._MAX, IORL)  // _MAX: Maximum Base Address
                CreateByteField (BUF0, 0x05, IORH)
                CreateWordField (BUF0, \_SB.PCI0.UAR4._CRS._Y14._INT, IRQL)  // _INT: Interrupts
                Local0 = FUIO (0x03)
                Switch (ToInteger (Local0))
                {
                    Case (Zero)
                    {
                        IOLO = 0xE8
                        IOHI = 0x02
                        IORL = 0xE8
                        IORH = 0x02
                    }
                    Case (One)
                    {
                        IOLO = 0xF8
                        IOHI = 0x02
                        IORL = 0xF8
                        IORH = 0x02
                    }
                    Case (0x02)
                    {
                        IOLO = 0xE8
                        IOHI = 0x03
                        IORL = 0xE8
                        IORH = 0x03
                    }
                    Case (0x03)
                    {
                        IOLO = 0xF8
                        IOHI = 0x03
                        IORL = 0xF8
                        IORH = 0x03
                    }

                }

                IRQL = (One << (FRUI (0x03) & 0x0F))
                Return (BUF0) /* \_SB_.PCI0.UAR4._CRS.BUF0 */
            }
        }
    }

    Scope (_SB.I2CA)
    {
        Device (TPD1)
        {
            Name (_HID, "ELAN2611")  // _HID: Hardware ID
            Name (_CID, "PNP0C50" /* HID Protocol Device (I2C bus) */)  // _CID: Compatible ID
            Name (_UID, 0x05)  // _UID: Unique ID
            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    I2cSerialBusV2 (0x0015, ControllerInitiated, 0x00061A80,
                        AddressingMode7Bit, "\\_SB.I2CA",
                        0x00, ResourceConsumer, , Exclusive,
                        )
                    GpioInt (Level, ActiveLow, ExclusiveAndWake, PullUp, 0x0000,
                        "\\_SB.GPIO", 0x00, ResourceConsumer, ,
                        )
                        {   // Pin list
                            0x0008
                        }
                })
                Return (RBUF) /* \_SB_.I2CA.TPD1._CRS.RBUF */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (((TPOS >= 0x60) & (THPD == 0x15)))
                {
                    Return (0x0F)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_DSW, 3, NotSerialized)  // _DSW: Device Sleep Wake
            {
                If (Arg0){}
                Else
                {
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                If ((Arg0 == ToUUID ("3cdff6f7-4267-4555-ad05-b30a3d8938de") /* HID I2C Device */))
                {
                    Switch (ToInteger (Arg2))
                    {
                        Case (Zero)
                        {
                            Switch (ToInteger (Arg1))
                            {
                                Case (One)
                                {
                                    Return (Buffer (One)
                                    {
                                         0x03                                             // .
                                    })
                                }
                                Default
                                {
                                    Return (Buffer (One)
                                    {
                                         0x00                                             // .
                                    })
                                }

                            }
                        }
                        Case (One)
                        {
                            Return (One)
                        }
                        Default
                        {
                            Return (Zero)
                        }

                    }
                }
                Else
                {
                    Return (Buffer (One)
                    {
                         0x00                                             // .
                    })
                }
            }
        }
    }

    Scope (_SB.I2CA)
    {
        Device (TPD0)
        {
            Name (_HID, "GXTP7863")  // _HID: Hardware ID
            Name (_CID, "PNP0C50" /* HID Protocol Device (I2C bus) */)  // _CID: Compatible ID
            Name (_UID, 0x05)  // _UID: Unique ID
            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    I2cSerialBusV2 (0x005D, ControllerInitiated, 0x00061A80,
                        AddressingMode7Bit, "\\_SB.I2CA",
                        0x00, ResourceConsumer, , Exclusive,
                        )
                    GpioInt (Level, ActiveLow, ExclusiveAndWake, PullUp, 0x0000,
                        "\\_SB.GPIO", 0x00, ResourceConsumer, ,
                        )
                        {   // Pin list
                            0x0008
                        }
                })
                Return (RBUF) /* \_SB_.I2CA.TPD0._CRS.RBUF */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (((TPOS >= 0x60) & (THPD == 0x5D)))
                {
                    Return (0x0F)
                }
                Else
                {
                    Return (Zero)
                }
            }

            Method (_DSW, 3, NotSerialized)  // _DSW: Device Sleep Wake
            {
                If (Arg0){}
                Else
                {
                }
            }

            Method (_PS0, 0, NotSerialized)  // _PS0: Power State 0
            {
            }

            Method (_PS3, 0, NotSerialized)  // _PS3: Power State 3
            {
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                If ((Arg0 == ToUUID ("3cdff6f7-4267-4555-ad05-b30a3d8938de") /* HID I2C Device */))
                {
                    Switch (ToInteger (Arg2))
                    {
                        Case (Zero)
                        {
                            Switch (ToInteger (Arg1))
                            {
                                Case (One)
                                {
                                    Return (Buffer (One)
                                    {
                                         0x03                                             // .
                                    })
                                }
                                Default
                                {
                                    Return (Buffer (One)
                                    {
                                         0x00                                             // .
                                    })
                                }

                            }
                        }
                        Case (One)
                        {
                            Return (One)
                        }
                        Default
                        {
                            Return (Zero)
                        }

                    }
                }
                Else
                {
                    Return (Buffer (One)
                    {
                         0x00                                             // .
                    })
                }
            }
        }
    }

    Scope (_SB.I2CD)
    {
        Device (PSX8)
        {
            Name (_HID, "PS883008")  // _HID: Hardware ID
            Name (_UID, One)  // _UID: Unique ID
            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    I2cSerialBusV2 (0x0008, ControllerInitiated, 0x00061A80,
                        AddressingMode7Bit, "\\_SB.I2CD",
                        0x00, ResourceConsumer, , Exclusive,
                        )
                })
                Return (RBUF) /* \_SB_.I2CD.PSX8._CRS.RBUF */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Return (0x0F)
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                Return (Buffer (One)
                {
                     0x00                                             // .
                })
            }
        }

        Device (PS11)
        {
            Name (_HID, "PS883011")  // _HID: Hardware ID
            Name (_UID, One)  // _UID: Unique ID
            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    I2cSerialBusV2 (0x0011, ControllerInitiated, 0x00061A80,
                        AddressingMode7Bit, "\\_SB.I2CD",
                        0x00, ResourceConsumer, , Exclusive,
                        )
                })
                Return (RBUF) /* \_SB_.I2CD.PS11._CRS.RBUF */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Return (0x0F)
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                If ((Arg0 == ToUUID ("9b424cba-d155-4ddb-a898-e10a69bbcf96") /* Unknown UUID */))
                {
                    Switch (ToInteger (Arg2))
                    {
                        Case (One)
                        {
                            Return (Buffer (One)
                            {
                                 0x0F                                             // .
                            })
                        }
                        Case (0x02)
                        {
                            ^^^PCI0.LPC0.EC0.ECCC (0x34, 0xA0, Zero, Zero)
                            Return (Buffer (One)
                            {
                                 0x01                                             // .
                            })
                        }
                        Case (0x03)
                        {
                            ^^^PCI0.LPC0.EC0.ECCC (0x34, 0xA1, Zero, Zero)
                            Return (Buffer (One)
                            {
                                 0x01                                             // .
                            })
                        }
                        Case (0x04)
                        {
                            Return (Buffer (One)
                            {
                                 0x01                                             // .
                            })
                        }

                    }
                }

                Return (Buffer (One)
                {
                     0x00                                             // .
                })
            }
        }

        Device (PSXA)
        {
            Name (_HID, "PS88300A")  // _HID: Hardware ID
            Name (_UID, One)  // _UID: Unique ID
            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    I2cSerialBusV2 (0x000A, ControllerInitiated, 0x00061A80,
                        AddressingMode7Bit, "\\_SB.I2CD",
                        0x00, ResourceConsumer, , Exclusive,
                        )
                })
                Return (RBUF) /* \_SB_.I2CD.PSXA._CRS.RBUF */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Return (0x0F)
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                Return (Buffer (One)
                {
                     0x00                                             // .
                })
            }
        }

        Device (PSXF)
        {
            Name (_HID, "PS88300F")  // _HID: Hardware ID
            Name (_UID, One)  // _UID: Unique ID
            Method (_CRS, 0, NotSerialized)  // _CRS: Current Resource Settings
            {
                Name (RBUF, ResourceTemplate ()
                {
                    I2cSerialBusV2 (0x000F, ControllerInitiated, 0x00061A80,
                        AddressingMode7Bit, "\\_SB.I2CD",
                        0x00, ResourceConsumer, , Exclusive,
                        )
                })
                Return (RBUF) /* \_SB_.I2CD.PSXF._CRS.RBUF */
            }

            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                Return (0x0F)
            }

            Method (_DSM, 4, Serialized)  // _DSM: Device-Specific Method
            {
                Return (Buffer (One)
                {
                     0x00                                             // .
                })
            }
        }
    }
}


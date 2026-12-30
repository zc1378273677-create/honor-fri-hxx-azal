// SPDX-License-Identifier: GPL-2.0-only
// HONOR FRI-HXX C233, EC 1.15. Linux acpi-fan telemetry only.
DefinitionBlock ("", "SSDT", 2, "FRIHXX", "FRIFAN01", 1)
{
    External (\GFNS, MethodObj, BuffObj, {BuffObj})

    Scope (\_SB)
    {
        Device (HFN0)
        {
            Name (_HID, EisaId ("PNP0C0B"))
            Name (_UID, Zero)

            Method (_STA, 0, NotSerialized)
            {
                If (CondRefOf (\GFNS)) { Return (0x0F) }
                Return (Zero)
            }

            // Revision 0, unknown control, unknown speed on query failure.
            Method (_FST, 0, Serialized)
            {
                Local0 = Package (3) { Zero, 0xFFFFFFFF, 0xFFFFFFFF }
                Local1 = \GFNS (Buffer (8) { 0x02, 0x08, 0x00 })
                If (ObjectType (Local1) != 0x03) { Return (Local0) }
                If (SizeOf (Local1) != 0x0100) { Return (Local0) }
                If (DerefOf (Local1 [Zero]) != Zero) { Return (Local0) }
                If (Mid (Local1, 3, 0xFD) != Buffer (0xFD) {}) { Return (Local0) }

                // GFNS writes a little-endian Word at offset 1. The underlying
                // EC accessor returns FF on timeout, including partial reads.
                Local2 = DerefOf (Local1 [One])
                Local3 = DerefOf (Local1 [0x02])
                If ((Local2 == 0xFF) || (Local3 == 0xFF)) { Return (Local0) }
                Local4 = (Local3 << 8) | Local2
                If (Local4 <= 10000) { Local0 [0x02] = Local4 }
                Return (Local0)
            }
        }
    }
}

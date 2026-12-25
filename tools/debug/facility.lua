-- Debug warp into a base facility a mission-1 save hides (hangar, arena): point the office icon of every
-- base layout (ov6 "BASE" structs) at that facility's FCLT list, so A on the office opens it.
-- --var ITEM=0x30 (hangar) or ITEM=0x3C (arena): offset of the facility's list pointer in the struct.
local BASES = { 0x021D6158, 0x021D5EF0, 0x021D5FA0, 0x021D6050, 0x021D61B0, 0x021D6100, 0x021D5F48, 0x021D5FF8,
                0x021D60A8 }
L.on_frame(function()
  for _, b in ipairs(BASES) do
    if memory.readdword(b) == 0x45534142 and memory.readdword(b + 4) == 0xEC then
      memory.writedword(b + 0x18, memory.readdword(b + ITEM))
    end
  end
end)

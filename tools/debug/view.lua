-- String viewer: when the game fetches message 37 of station_01 (command post, M-01), hand it VIEW_HEX instead.
-- Getter ov0 02046AD8(reader, index, part); at 02046B8C r10 = string start, r4 = end, r6 = index.
-- Set by tools/debug/view.py: --var "VIEW_HEX='..'" (the parts, NUL-joined and NUL-terminated).
local BUF = 0x023C0000
local len = #VIEW_HEX / 2
L.on_exec(0x02046B8C, function()
  -- r5 = part: 0 covers every part but the last
  if memory.getregister("arm9.r6") == 37 and memory.getregister("arm9.r5") == 0 then
    for i = 1, len do -- written here: a loaded state overwrites RAM set up earlier
      memory.writebyte(BUF + i - 1, tonumber(VIEW_HEX:sub(2 * i - 1, 2 * i), 16))
    end
    memory.setregister("arm9.r10", BUF)
    memory.setregister("arm9.r4", BUF + len)
    L.log("VIEW shown")
  end
end)

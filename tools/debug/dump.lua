-- Dump main RAM (4 MB) to DUMP at frame AT (default 5): --var "DUMP='work/re/ram.bin'"
L.on_frame(function(n)
  if n == (AT or 5) then
    local f = assert(io.open(ROOT .. DUMP, "wb"))
    for a = 0x02000000, 0x023FFFFF, 0x1000 do
      local t = memory.readbyterange(a, 0x1000)
      local s = {}
      for i = 1, 0x1000 do s[i] = string.char(t[i]) end
      f:write(table.concat(s))
    end
    f:close()
    L.log("DUMPED " .. n)
  end
end)

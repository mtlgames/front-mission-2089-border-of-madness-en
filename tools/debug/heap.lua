-- Free memory of the game's heaps (NitroSDK ExpHeap; alloc = 02010EF8(heap, size, align)). Logs every new low:
-- "HEAP <heap> <size of the heap> free <total> largest <block> frame <n>", and "ALLOCFAIL <heap> <size> free <total>
-- largest <block> lr <caller>" when a request is bigger than the largest free block.
local heaps, frame = {}, 0

local function free(h)
  local total, big, b, n = 0, 0, memory.readdword(h + 0x24), 0
  while b >= 0x02000000 and b < 0x02400000 and n < 4000 and memory.readword(b) == 0x4652 do -- 'FR'
    local size = memory.readdword(b + 4)
    total, big, b, n = total + size, math.max(big, size), memory.readdword(b + 12), n + 1
  end
  return total, big
end

L.on_exec(0x02010EF8, function()
  local h, size = memory.getregister("arm9.r0"), memory.getregister("arm9.r1")
  if not heaps[h] then
    heaps[h] = {total = 0x7FFFFFFF, big = 0x7FFFFFFF}
    L.log(string.format("HEAPHEAD %08X sig %08X start %08X end %08X", h, memory.readdword(h),
      memory.readdword(h + 0x18), memory.readdword(h + 0x1C)))
  end
  if size > 0x400 then
    local total, big = free(h)
    local low = heaps[h]
    if total < low.total - 0x400 or big < low.big - 0x400 then
      low.total, low.big = math.min(low.total, total), math.min(low.big, big)
      L.log(string.format("HEAP %08X %d free %d largest %d frame %d", h,
        memory.readdword(h + 0x1C) - memory.readdword(h + 0x18), total, big, frame))
    end
    if size > big then
      L.log(string.format("ALLOCFAIL %08X %d free %d largest %d lr %08X", h, size, total, big,
        memory.getregister("arm9.r14")))
    end
  end
end)

L.on_frame(function(n) frame = n end)

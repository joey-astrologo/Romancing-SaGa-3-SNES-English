-- Isolated Pidona business event. The reset and SRAM checks run in opening.lua.
return function(root, hook, entry, read, word, fail, tick, panels)
local spanish = os.getenv("RS_VERSION") == "spanish"
local frame, redirected = 0, false
local function write(a, v) emu.write(a, v, emu.memType.snesWorkRam) end
hook(spanish and 0xC01B58 or 0xC01B4C, function()
    local event = word(0x8D)
    entry("request", string.format("%03X %02X", event, read(0xF4D8)))
    if event == 0x846 and not redirected then
        redirected = true
        write(0x8D, 0xCB)
        write(0x8E, 0x0A)
        write(0xF4D8, 0x10 + read(0xF4D8)%16)
        entry("redirect", string.format("%03X %02X", word(0x8D), read(0xF4D8)))
    end
end)
hook(0xC40000, function()
    entry("trade", string.format("%02X %02X", read(0x1315), read(0x1316)))
end)

-- Pair the dispatch ID with the actual address and byte count at the text routine.
local pending
hook(spanish and 0xC43A1B or 0xC43A89, function()
    pending = "company " .. (emu.getState()["cpu.a"] % 256)
end)
hook(spanish and 0xC43A2F or 0xC43AA8, function()
    pending = "message " .. emu.getState()["cpu.a"]
end)
hook(spanish and 0xC43998 or 0xC439FB, function()
    if not pending then return end
    local cpu = emu.getState()
    local x = cpu["cpu.x"]
    entry("render", string.format("%s %02X%04X %d", pending, x%256, cpu["cpu.a"], x//256))
    pending = nil
end)

local keys = {[1200]="right", [1260]="a", [1380]="right", [1500]="right",
              [1620]="a", [1740]="a", [1860]="a", [1980]="a", [2100]="a"}
if spanish then keys[2220] = "a" end
if panels then keys=panels.keys end
emu.addEventCallback(function()
    local key = keys[frame-frame%60]
    if frame >= 120 and frame < 300 and frame%30 < 4 then key = "start"
    elseif frame >= 330 and frame < 334 then key = "a"
    elseif frame >= 540 and frame < 820 and frame%30 < 4 then
        key = frame >= 600 and frame < 690 and "start" or "a"
    elseif frame%60 >= 4 then key = nil end
    if key then emu.setInput({[key]=true}, 0) end
end, emu.eventType.inputPolled)

local shots = {[1200]="board", [1260]="buy", [1380]="winery", [1500]="sugar",
               [1620]="fisheries", [1680]="confirm", [1920]="bid",
               [spanish and 2220 or 2040]="funds", [spanish and 2340 or 2220]="raised"}
if panels then shots=panels.shots end
local function long(a) return word(a) + word(a+2)*65536 end
emu.addEventCallback(function()
    frame = tick()
    local name = shots[frame]
    if not name then return end
    entry("screen", name)
    entry("state", string.format("%d %d %d %d %08X %08X %08X %08X",
          long(0xFA8B), read(0xA26), read(0xB01), long(0xB06), long(0xB0C),
          long(0xAA47), long(0xAAA2), long(0xA00)))
    local file = assert(io.open(root .. name .. ".png", "wb"))
    file:write(emu.takeScreenshot())
    file:close()
    if name == "raised" or (panels and frame==panels.last) then
        entry("done", name)
        emu.stop(0)
    end
end, emu.eventType.endFrame)
end

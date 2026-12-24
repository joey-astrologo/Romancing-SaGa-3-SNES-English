-- Japanese Rev 1 and optional business comparisons. Capture from the live SNES bus before and after event selection.
local root = assert(os.getenv("RS_OUT")) .. "/"
local log = assert(io.open(root .. "trace.tsv", "w"))
local business = os.getenv("RS_BUSINESS")
local battle = os.getenv("RS_BATTLE") == "1"
local syncOpening = battle and os.getenv("RS_SYNC_OPENING") == "1"
local tavernHold = tonumber(os.getenv("RS_TAVERN_HOLD"))
local arrivalHold = tonumber(os.getenv("RS_ARRIVAL_HOLD"))
local ability = os.getenv("RS_ABILITY") == "1"
local scenario = os.getenv("RS_DIALOGUE") or ""
local dialogue = scenario ~= ""
local tavern = scenario:match("^tavern%-")
local rename = os.getenv("RS_CUSTOM_JULIAN") or os.getenv("RS_CUSTOM_SARAH") or not os.getenv("RS_KEEP_NAME") and (scenario == "renamed" or scenario == "tavern-thomas" or scenario == "tavern-ellen")
local inRequest, captureAt, captureName = false, nil, nil
local npc = ({town=0, victory=1, defeat=2})[scenario]
local names = scenario == "renamed" or scenario == "fixed"
local blocked = scenario == "blocked-actor" or scenario == "blocked-story"
local door = scenario == "door"
local english = os.getenv("RS_ENGLISH") == "1"
local combined = os.getenv("RS_COMBINED") == "1"
local selector = os.getenv("RS_DIRECTORY") == "1" and 0xFA58E0 or 0xFA5800
local moved = english or os.getenv("RS_MOVED") == "1"
local trial = os.getenv("RS_OPENING_MOVE")
local firstLine = os.getenv("RS_FIRST_LINE")
local storm = tonumber(os.getenv("RS_STORM"))
local shifted = trial == "shift"
local namePC = 0x1509 + (shifted and 0xE060-0x1399 or 0) + (firstLine and 35 or 0) + (storm and 117 or 0)
local named = os.getenv("RS_NAME_WINDOW") == "1"
local upper = os.getenv("RS_UPPER") == "1"
if named then namePC = upper and 0xE336 or 0xE2B7 end
local roomStart
local choice = blocked or scenario == "wait" or scenario == "prepare"
local frame, initialized = 0, false
local route = tonumber(os.getenv("RS_ROUTE") or "0")
local last = tonumber(os.getenv("RS_LAST") or "1760")
local clouds = tonumber(os.getenv("RS_CLOUDS"))
-- On the two neighboring routes there is no extra page or input.
local delay = storm and route ~= 2 and route ~= 3 and storm or 0
local turn = rename and 1800 or (dialogue and 1440 or 1500)
local nameTurn = (rename and 1950 or (dialogue and 1590 or 1680)) + delay
local function entry(kind, value)
    log:write(frame, "\t", kind, "\t", value, "\n")
    log:flush()
end
local function hook(address, fn)
    emu.addMemoryCallback(fn, emu.callbackType.exec, address, address,
                          emu.cpuType.snes, emu.memType.snesMemory)
end
local function read(addr) return emu.read(addr, emu.memType.snesWorkRam) end
local function word(addr) return read(addr) + 256 * read(addr+1) end
local branch = os.getenv("RS_BRANCH")
local afterReturn = os.getenv("RS_RETURN")
local menus = os.getenv("RS_MENUS")
local linked = scenario=="linked" and dofile(assert(os.getenv("RS_LINKED")))(root,hook,read,word,function() return frame end,entry)
local windows = os.getenv("RS_WINDOWS")
if windows then dofile(windows)(root,hook,read,word,function() return frame end) end
local ride = os.getenv("RS_RIDE")
if ride then ride = dofile(ride)(root,hook,read,word,function() return frame end) end
local arrival = tonumber(os.getenv("RS_ARRIVAL"))
local exchange = tonumber(os.getenv("RS_EXCHANGE"))
local kitchen = tonumber(os.getenv("RS_KITCHEN"))
local ship = tonumber(os.getenv("RS_SHIP"))
local ending = tonumber(os.getenv("RS_ENDING"))
local sinon = os.getenv("RS_SINON")
if sinon then sinon = dofile(sinon)(root,hook,read,word,function() return frame end,arrival,exchange,kitchen,ship,ending) end
local fit = os.getenv("RS_OPENING_FIT")
if fit then fit = dofile(fit)(root, hook, read, word) end
local font
if firstLine then
    assert(shifted and not fit and not english and not moved)
    font = dofile(firstLine)(root, hook, read, word, function() return frame end, storm, named, upper)
elseif english or (scenario == "wait" or scenario == "prepare") and not moved then
    local snapshot = dofile(assert(os.getenv("RS_TILES")))(root)
    if english then
        assert(os.getenv("RS_PREVIEW") == "0")
        font = dofile(assert(os.getenv("RS_CARTRIDGE")))(root,hook,read,word,snapshot)
    else
        font = dofile(assert(os.getenv("RS_FONT")))(root,hook,read,word,os.getenv("RS_PREVIEW")=="1",snapshot)
    end
end
local function fail(msg)
    entry("failure", msg)
    emu.stop(1)
end

-- Watch the entire proposed 128-glyph allocation, including HiROM aliases.
-- Log one index per sequential 64-byte glyph read on both cartridges.
local storage = os.getenv("RS_STORAGE")
local maskLog, remaining
if storage then
    local slots = storage == "slots"
    assert(combined and (storage == "base" or storage == "trial" or slots))
    local trialFont = storage ~= "base"
    local populated = slots and 128 or ending and 44 or ship and 43 or exchange and 42 or arrival and 40 or ride and 38 or 36
    local origin = trialFont and 0xEDD000 or 0xFCE400
    local expected
    maskLog = assert(io.open(root.."masks.bin","wb"))
    remaining = 0
    local function observe(addr)
        if arrival and word(0xD51B)==0x84A then
            if addr >= 0xFCE400 and addr < 0xFC1B63+(ending or ship or kitchen or exchange or arrival) then return end
            if not ending and exchange and addr>=(ship and 0xFCE8C0 or 0xFCEB80) and addr<0xFCED40 and read(0x7A)==0x7E then return end
        end
        local offset = addr - origin
        if offset < 0 or offset >= populated*64 or
           (remaining == 0 and offset%64 ~= 0) or (remaining ~= 0 and addr ~= expected) then
            return fail(string.format("unexpected mask read at %06X",addr))
        end
        if remaining == 0 then
            maskLog:write(string.char(offset//64))
            remaining = 64
        end
        remaining, expected = remaining-1, addr+1
    end
    for _,bank in ipairs({0x2D,0x6D,0xAD,0xED,0x3C,0x7C,0xBC,0xFC}) do
        local new = bank%64 == 0x2D
        local first = bank*65536 + (new and 0xD000 or 0xE400)
        local stop = first + (new and 8192 or exchange and 2368 or 2304)-1
        emu.addMemoryCallback(observe,emu.callbackType.read,first,stop,emu.cpuType.snes,emu.memType.snesMemory)
        emu.addMemoryCallback(function() fail("executed font data") end,emu.callbackType.exec,
                              first,stop,emu.cpuType.snes,emu.memType.snesMemory)
    end
end

-- The reset vector is $00:FF00. Test an isolated cartridge at the first instruction.
hook(0x00FF00, function()
    if initialized then return fail("reset during replay") end
    if battle or dialogue or ability or business or trial then
        -- Pin Mesen's random power-on state before the first instruction.
        -- Ordinary boot tests keep their independent cold starts.
        local power = assert(io.open(os.getenv("RS_POWER"), "rb"))
        emu.loadSavestate(power:read("*all"))
        power:close()
        for i=0,131071 do
            emu.write(i, (i*37+2)%256, emu.memType.snesWorkRam)
        end
    end
    local file = assert(io.open(root .. "initial.srm", "rb"))
    local seed = file:read("*all")
    file:close()
    if #seed ~= 8192 then return fail("wrong SRAM length") end
    for i=1,#seed do
        emu.write(0x305FFF+i, seed:byte(i), emu.memType.snesMemory)
    end
    for i=1,#seed do
        if emu.read(0x305FFF+i, emu.memType.snesMemory, false) ~= seed:byte(i) then
            return fail("SRAM readback at " .. tostring(i-1))
        end
    end
    initialized = true
    entry("sram", #seed)
end)
if business then
    dofile(business)(root, hook, entry, read, word, fail, function()
        frame = frame + 1
        return frame
    end)
    return
end
if choice or door then
    -- Catch stale reads in the trial and any unexpected use of the candidate
    -- range by the original game on these same routes.
    local first, lastByte = 0xFA5800, 0xFA5FBF
    if moved then first, lastByte = 0xFB08B4, 0xFB08F9 end
    emu.addMemoryCallback(function(addr)
        fail(string.format("unexpected script read at %06X",addr))
    end, emu.callbackType.read, first, lastByte, emu.cpuType.snes, emu.memType.snesMemory)
    hook(selector, function()
        if not moved then return fail("unexpected execution in candidate space") end
        entry("selector", string.format("%03X",word(0x8D)))
    end)
end
if trial then
    local first, lastByte = 0xFCE029, 0xFCED7F
    if shifted then first, lastByte = 0xFC1399, 0xFC1563 end
    emu.addMemoryCallback(function(addr)
        fail(string.format("unexpected opening read at %06X",addr))
    end, emu.callbackType.read, first, lastByte, emu.cpuType.snes, emu.memType.snesMemory)
    hook(combined and selector or 0xFCE030, function()
        if not shifted then return fail("unexpected opening selector") end
        entry("selector", string.format("%03X",word(0x8D)))
    end)
end
hook(0xC01B8E, function()
    if word(0xD51B) == 0x401 then roomStart = word(0x78) end
    entry("event", string.format("%03X %02X %04X %04X",
          word(0xD51B), read(0x7A), word(0x78), word(0x7B)))
end)
local function hex(addr, count)
    local bytes = {}
    for i=0,count-1 do bytes[#bytes+1] = string.format("%02X", read(addr+i)) end
    return table.concat(bytes)
end
hook(0xC01B4C, function()
    if choice and word(0xD51B) == 0x401 then
        entry("transfer", string.format("%02X%04X %03X",read(0x7A),word(0x78),word(0x8D)))
    end
    if word(0xD51B) == 0x846 then
        entry("step", string.format("%02X%04X %03X",read(0x7A),word(0x78),word(0x8D)))
    end
end)
hook(0xC01BC6, function()
    local id, pc = word(0xD51B), word(0x78)
    if (choice and id == 0x400) or (door and id == 0x402)
        or (trial and (id == 0x845 or id == 0x847)) then
        entry("adjacent", string.format("%02X%04X",read(0x7A),pc))
    end
    if choice and id == 0x401 then
        local offset = pc - roomStart
        -- Isolated negative cases change one low nibble on re-entry only.
        if blocked and offset == 2 and frame > 9000 then
            local actor = scenario == "blocked-actor"
            local addr, value = actor and 0xF485 or 0xF4AA, actor and 0xA or 3
            local before = read(addr)
            emu.write(addr, before-before%16+value, emu.memType.snesWorkRam)
            entry("fixture", string.format("%04X %02X %02X",addr,before,read(addr)))
        end
        local opcode = emu.read(read(0x7A)*65536+pc,emu.memType.snesMemory,false)
        if opcode == 0x26 or opcode == 0x27 then
            entry("menu", string.format("%04X %d %d",pc,read(0xD3BF),read(0xD3C1)))
        end
    end
    if id == 0x846 then
        local bank = read(0x7A)
        local value = emu.read(bank*65536 + pc, emu.memType.snesMemory, false)
        local state = ""
        if bank == 0xFC and value == 0x17 then
            -- Check the live join, action or placement arguments before dispatch.
            local service = emu.read(0xFC0000 + pc + 1, emu.memType.snesMemory, false)
            state = " " .. hex(0xEF00, ({[0x26]=1,[0x20]=3,[0x2E]=4})[service] or 4)
        elseif bank == 0xFC and value == 0x11 then
            state = " " .. hex(0xF000,1) .. " " .. hex(0xF482,2) .. " " .. hex(0xF322,7)
        end
        entry("step", string.format("%02X%04X %02X",bank,pc,value) .. state)
    end
    if tavern and (id == 0x84A or id == 0x84B) then
        local bank = read(0x7A)
        local actual = pc
        if arrival and bank == 0xFC and id == 0x84A then
            if ending and pc>=0x1B5D+ending then pc = pc-ending
            elseif ending and pc>=0x1ABC+ship then pc = 0
            elseif ship and pc>=0x1ABA+ship then pc = pc-ship
            elseif ship and pc==0xE6E7 then pc = 0x1AA2
            elseif ship and pc==0xE6E8 then pc = 0x1AA3
            elseif ship and pc>=0x1A84+kitchen then pc = 0
            elseif kitchen and pc >= 0x1A53+kitchen then pc = pc-kitchen
            -- Expanded text is not a later stock branch or follow-up pause.
            elseif kitchen and pc >= 0x19F9+exchange then pc = 0
            elseif exchange and pc >= 0x19E2+exchange then pc = pc-exchange
            elseif exchange and pc == 0xE55E then pc = 0x19CC
            else pc = pc-arrival end
        end
        if bank == 0xFC and pc == 0x19A7 then inRequest = true end
        if inRequest or (bank == 0xFC and
           (pc == 0x1A6D or pc == 0x1A72 or pc == 0x1A77 or pc == 0x1B60 or
            pc == 0x1AA2 or pc == 0x1AA3 or pc == 0x1B92 or pc == 0x1B93)) then
            local value = emu.read(bank*65536+actual, emu.memType.snesMemory, false)
            entry("read", string.format("%02X%04X %02X", bank, actual, value))
        end
        if bank == 0xFC then
            if pc == 0x19E5 then inRequest = false end
            local shot = ({[0x19CC]="request", [0x19E2]="answer",
                           [0x1AA2]="follow", [0x1B92]="follow"})[pc]
            if shot then captureAt, captureName = frame + 8, shot end
        end
    elseif not dialogue then
        if id == 0x846 then entry("fetch", string.format("%04X", pc)) end
    elseif names and id == 0x846 and (pc == namePC or pc == namePC+2 or read(0x7A) == 0x7E)
        or choice and id == 0x401
        or npc and (id == 0x716 or id == 0x71B or id == 0x71C) then
        entry("fetch", string.format("%02X%04X", read(0x7A), pc))
    end
end)
if ability then
    -- Monitor the skill reader and its ROM data without changing game state.
    hook(0xC542A1, function()
        entry("skill", string.format("%02X", emu.getState()["cpu.x"]))
    end)
    local function load(addr, value)
        if frame >= 16530 then entry("load", string.format("%06X %02X", addr, value)) end
    end
    for _, range in ipairs({{0xFD27C0,0xFD31BF}, {0xFE94C3,0xFE95C2}, {0xFD6000,0xFD77FF}}) do
        emu.addMemoryCallback(load, emu.callbackType.read, range[1], range[2],
                              emu.cpuType.snes, emu.memType.snesMemory)
    end
elseif tavern then
    hook(0xC01B4C, function()
        local event = word(0x8D)
        if event >= 0x84A and event <= 0x84C then
            entry("caller", string.format("%03X %03X %02X%04X %02X",
                  event, word(0xD51B), read(0x7A), word(0x78), read(0xF000)))
        end
    end)
    hook(0xC02F5F, function()
        if word(0xD51B) == 0x84A then
            entry("gate", string.format("%04X %02X", word(0x78), read(0xF483)))
        end
    end)
    hook(0xC031CB, function() if inRequest then entry("source", "player") end end)
    hook(0xC03196, function() if inRequest then entry("source", "table") end end)
elseif names then
    hook(0xC03188, function()
        entry("player", hex(0xF000,1) .. " " .. hex(0xF300,8))
    end)
    hook(0xC031CB, function() entry("source", "player") end)
    hook(0xC03196, function() entry("source", "table") end)
    hook(0xC0327E, function()
        local size = word(0x7B) - word(0x78)
        if size < 1 or size > 8 then return fail("bad name size") end
        entry("expanded", hex(word(0x78),size))
    end)
elseif choice then
    hook(0xC02779, function()
        if word(0xD51B) == 0x401 then
            entry("inline", string.format("%02X%04X",read(0x7A),word(0x78)))
        end
    end)
    hook(0xC02F5F, function()
        if word(0xD51B) == 0x401 then
            entry("gate", string.format("%04X %X %X",word(0x78),read(0xF4AA)%16,read(0xF485)%16))
        end
    end)
    hook(0xC02E73, function()
        entry("choice", string.format("%04X %d %d",word(0x78),read(0xD3BF),read(0xD3C1)))
    end)
elseif door then
    -- Reach the following event in isolation from the same interaction as the NPC tests.
    hook(0xC01B4C, function()
        if word(0x8D) ~= 0x406 then return end
        emu.write(0x8D, 0x02, emu.memType.snesWorkRam)
        entry("fixture", string.format("406 %03X",word(0x8D)))
    end)
elseif npc then
    -- Isolated interpreter test. Substitute only this one interaction.
    hook(0xC01B4C, function()
        if word(0x8D) ~= 0x406 then return end
        local before = read(0xF4D9)
        emu.write(0x8D,0x16,emu.memType.snesWorkRam)
        emu.write(0x8E,0x07,emu.memType.snesWorkRam)
        emu.write(0xF4D9,before-before%16+npc,emu.memType.snesWorkRam)
        entry("fixture", string.format("406 %03X %02X %02X",word(0x8D),before,read(0xF4D9)))
    end)
end

local menu = {[16320]="select", [16440]="down", [16470]="a", [16500]="down",
              [16530]="a", [16650]="left"}
emu.addEventCallback(function()
    local function press(key) emu.setInput({[key]=true}, 0) end
    -- Juniper's invite ends two A pulses earlier. Leave the player on
    -- that page through both pulses for matched-time battle comparisons.
    if tavernHold and frame>=tavernHold and frame<tavernHold+60 then return end
    -- The complete Steam introduction reaches the final wait ten inputs earlier.
    if arrivalHold and frame>=arrivalHold and frame<arrivalHold+300 then return end
    if named and delay > 0 and frame >= nameTurn and frame < nameTurn+64 then
        if frame == nameTurn or frame == nameTurn+60 then
            press("a")
            entry("confirm", "A")
        end
        return
    end
    if delay > 0 and frame >= turn and frame < turn+delay+4 then
        -- A single press per page, with no press during printing.
        if frame == turn+delay-60 or frame == turn+delay then
            press("a")
            entry("confirm", "A")
        end
        return
    end
    if ability and frame >= 10680 then
        if frame >= 16141 then
            local key = menu[frame-frame%30]
            if key and frame%30 < 4 then press(key) end
        elseif frame < 10684 then press("down")
        elseif frame >= 10710 and frame < 10714 then press("a")
        elseif frame >= 10730 and frame < 10734 then press("up")
        elseif frame >= 10755 and (frame-10755)%30 < 4 then press("a") end
    elseif rename and frame >= 570 then
        if frame%30 >= 4 then return end
        if frame < 600 then press("right")
        elseif frame < 630 then press("down")
        elseif frame < 960 and frame%60 < 4 then press("right")
        elseif frame >= 960 and frame < 1020 then press("start")
        else press("a") end
    elseif (door or npc or linked) and frame >= 7800 then
        if frame < 7840 then press("up")
        elseif menus and frame>=7862 then return
        elseif afterReturn and frame>=8260 and (frame-8260)%180<2 then press("a")
        elseif branch=="raise" and frame>=8210 and frame<8214 then press("down")
        elseif branch and ((frame>=8260 and frame<8262) or (frame>=8360 and frame<8362) or
                           (frame>=8460 and frame<8462) or (frame>=8580 and frame<8582)) then press("a")
        elseif frame == 7860 or frame == 7861 or frame == 8030 or frame == 8031 or linked and (frame==8140 or frame==8141) then press("a") end
    elseif choice and frame >= 7800 then
        -- Walk downstairs, leave Monika's room, speak to the chancellor and return.
        if frame < 7824 then press("down")
        elseif frame < 7930 then press("left")
        elseif frame < 8100 then press("down")
        elseif frame < 8224 then press("left")
        elseif frame < 8300 then press("down")
        elseif frame >= 9000 and frame < 9040 then press("up")
        elseif blocked and frame >= 9040 then return
        elseif frame >= 9200 and frame < 9260 then
            if scenario == "prepare" and frame >= 9220 and frame < 9224 then press("down") end
        elseif frame%30 < 4 then press("a") end
    elseif frame >= 120 and frame < 300 and frame%30 < 4 then press("start")
    elseif frame >= 300 and frame < 304 and route >= 4 then press("down")
    elseif frame >= 330 and frame < 334 then press("a")
    elseif frame >= 375 and frame < 375+(route%4)*30 and (frame-375)%30 < 4 then press("down")
    elseif syncOpening and frame>=1200 and frame<1650 then
        -- Close Julian's translated pages in time for the same battle input clock.
        if frame%4==0 then press("a") end
    elseif frame >= 540 and frame%30 < 4 and (battle or dialogue or ability or frame < 1200 or frame%60 < 4) then
        press(frame >= 600 and frame < 690 and "start" or "a")
    end
end, emu.eventType.inputPolled)

-- Sample inside the stable pose before the lower two portraits animate.
-- The two roster pages reach their stable portrait poses on different frames.
local selection = route < 4 and 488 or 490
local shots = {[100]="logo", [296]="roster", [selection]="selection", [580]="name",
               [690]="star", [745]="profile", [1200]="scene", [1300]="julian",
               [1480]="ellen", [1540]="sarah", [1610]="thomas", [1650]="name_token",
               [1720]="laughter", [1780]="rain"}
if trial and route == 2 then
    shots = {[5800]="audience"}
elseif ability then
    shots = {[10680]="hand_axe", [10700]="tomahawk", [10730]="wolf", [10750]="fairy",
             [11485]="call", [11570]="throw", [11650]="damage", [12360]="remaining",
             [16740]="technique"}
elseif tavern or linked then
    shots = {}
elseif names then
    -- The narrow panel at the left changes brightness near frame 1590.
    -- Frame 956 is inside Sarah's walking pose after the eighth character.
    shots = scenario == "renamed" and {[956]="entry", [1950]="spoken"} or {[1586]="spoken"}
elseif blocked then
    shots = {[9220]="returned"}
elseif choice then
    shots = {[9170]="prompt", [9260]="options", [scenario == "wait" and 9770 or 9420]="outcome"}
elseif door then
    shots = {[7970]="locked"}
elseif npc then
    shots = {[7970]="reply"}
    if npc == 1 then shots[8110]="continued" end
end
emu.addEventCallback(function()
    frame = frame + 1
    if not initialized then return fail("reset hook missing") end
    if linked then linked(frame) end
    if ride then ride(frame) end
    if sinon then sinon(frame) end
    if font then font(frame) end
    if frame == clouds then
        if word(0xD51B) ~= 0x848 or word(0x78) ~= 0x183E or read(0x7A) ~= 0xFC then
            return fail("wrong scene after the opening")
        end
        local file = assert(io.open(root.."first/clouds.png","wb"))
        file:write(emu.takeScreenshot())
        file:close()
    end
    local name = shots[frame]
    if delay > 0 and frame >= turn-20 then
        name = frame >= turn-20+delay and shots[frame-delay] or nil
    end
    if named and delay > 0 then
        if name == "spoken" or name == "name_token" then name = nil end
        -- On the renamed route the sign at the left changes brightness near +40.
        local sample = scenario == "renamed" and 43 or 40
        if frame == nameTurn+sample and not tavern then name = names and "spoken" or "name_token" end
        if not dialogue and frame >= nameTurn+60 then name = shots[frame-delay-60] end
    end
    if frame == captureAt then name = captureName end
    if ability and ((name and frame < 16000) or frame == 11460) then
        -- Ellen, queued skill, target, weapon, WP, wolf HP, fairy HP.
        entry("combat", string.format("%02X %02X %02X %02X %d %d %d",
              read(0x2380),read(0x1563),read(0x1560),read(0x1565),
              read(0x239A),word(0x2014),word(0x2094)))
    end
    if battle then
        name = nil
        if frame == 11072 or frame == 12752 then
            local vram = {}
            for i=0x8000,0x8FFF do
                vram[#vram+1] = string.char(emu.read(i, emu.memType.snesVideoRam))
            end
            local file = assert(io.open(root .. "sprites_" .. frame .. ".bin", "wb"))
            file:write(table.concat(vram))
            file:close()
            entry("sprites", #vram)
        end
        if ((frame >= 11032 and frame <= 11104) or (frame >= 12720 and frame <= 12784)) and frame%8 == 0 then
            name = "battle_" .. frame
        end
    end
    if name then
        local file = assert(io.open(root .. name .. ".png", "wb"))
        file:write(emu.takeScreenshot())
        file:close()
        entry("screen", name)
    end
    if fit then fit(frame) end
    if frame >= last then
        if maskLog then
            maskLog:close()
            if remaining ~= 0 then return fail("partial mask read") end
        end
        if choice then entry("outcome", string.format("%X %02X",read(0xF4AA)%16,read(0x76))) end
        entry("done", route)
        log:close()
        emu.stop(0)
    end
end, emu.eventType.endFrame)

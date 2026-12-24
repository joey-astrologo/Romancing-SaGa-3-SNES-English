-- Assisted panel study only. A normal run writes exactly four party
-- bytes before each visit. Optional previews edit VRAM after the draw.
local root=assert(os.getenv("RS_OUT")).."/"
local points=assert(tonumber(os.getenv("RS_CURRENT")))
local maximum=assert(tonumber(os.getenv("RS_MAXIMUM")))
local function file(path)
    local f=assert(io.open(path,"rb"))
    local data=f:read("*all")
    f:close()
    return data
end
local function move(entry)
    local mem=emu.memType.snesVideoRam
    local tiles=file(root.."labels.bin")
    assert(#tiles==256)
    for row=0,1 do
        local base=0x9224+row*128
        for half=0,1 do
            local addr=base+half*64
            local data={}
            for i=0,5 do data[i]=emu.read(addr+i,mem) end
            local tile=(data[0]+data[1]*256)%1024
            assert(tile==0x270+8*row+2*half)
            for i=0,5 do emu.write(addr+i,data[(i+4)%6],mem) end
            if half==0 then
                entry("preview",string.format("%03X",tile))
                for k=0,127 do emu.write(tile*16+k,string.byte(tiles,row*128+k+1),mem) end
            end
        end
    end
end
local function install(path,hook,entry,read,word,fail,tick)
    local function stats(values)
        assert(read(0xf000)==7)
        for i,v in ipairs(values) do emu.write(0xf019+i,v,emu.memType.snesWorkRam) end
        entry("stats",string.format("%d/%d %d/%d",table.unpack(values)))
    end
    local function atFrame()
        local frame=tick()
        if frame==7970 then stats({points,maximum,0,0}) end
        if frame==8150 then stats({0,0,points,maximum}) end
        if (frame==8020 or frame==8200) and os.getenv("RS_PREVIEW_LABELS") then move(entry) end
        return frame
    end
    dofile(assert(os.getenv("RS_DIRECT")))(path,hook,entry,read,word,fail,atFrame)
end
local room=os.getenv("RS_ROOM")
if not room then return install end
local frame=7800
local log=assert(io.open(root.."trace.tsv","w"))
local function entry(k,v) log:write(frame,"\t",k,"\t",v,"\n") log:flush() end
local function hook(a,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
local function read(x) return emu.read(x,emu.memType.snesWorkRam) end
local function word(x) return read(x)+256*read(x+1) end
hook(0x00FF00,function()
    emu.loadSavestate(file(room))
    assert(read(0xF000)==7 and read(0xF002)==4)
    entry("fixture","Katarina")
end)
install(root,hook,entry,read,word,error,function()
    frame=frame+1
    return frame
end)

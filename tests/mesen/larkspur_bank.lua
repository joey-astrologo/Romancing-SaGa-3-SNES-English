-- Daisy and independent 73 reader controls. Same inputs for every cartridge.
local root=os.getenv('RS_OUT')
local out=assert(io.open(root..'/routes.bin','wb'))
local trace=assert(io.open(root..'/edges.tsv','w'))
local clocks=assert(io.open(root..'/clocks.bin','wb'))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function write(addr,val)
    emu.write(addr,val%256,emu.memType.snesWorkRam)
end
local edges={0,1,0x3d02,0x3fff,0x4000,0x402b,0x7f82,0x7fff,0x8000,0x82ab,0xc302,0xbfff,0xc000,0xc62b,0xfffe,0xffff}
local modes={0,15,16,256}
local n,started,entered=0,nil,0
local main=256*#edges*#modes
local count=main+114*#modes
local bank,at,mode
local extra=os.getenv('RS_STORY_BANKS')
local spans={}
local total=count+131072
if extra then
    for b,a,z in extra:gmatch('(%x+):(%x+):(%x+)') do
        local lo,hi=tonumber(a,16),tonumber(z,16)
        spans[#spans+1]={bank=tonumber(b,16),first=total,at=lo,limit=total+hi-lo}
        total=total+hi-lo
    end
end
hook(0xc01c20,function()
    assert(not started)
    if n==total then
        clocks:close()
        out:close()
        trace:close()
        emu.stop(0)
        return
    end
    if n<main then
        bank=n//(#edges*#modes)
        at=edges[(n//#modes)%#edges+1]
        mode=modes[n%#modes+1]
    elseif n<count then
        bank,at,mode=0xef,0x892c+(n-main)//#modes,modes[n%#modes+1]
    elseif n<count+131072 then
        bank,at,mode=0x75-2*((n-count)//65536),(n-count)%65536,0
    else
        for _,s in ipairs(spans) do
            if n<s.limit then
                bank,at,mode=s.bank,s.at+n-s.first,0
                break
            end
        end
    end
    local cursor=(at+1)%65536
    write(0x78,cursor)
    write(0x79,cursor//256)
    write(0x7a,bank)
    write(0x8d,mode)
    write(0x8e,mode//256)
    entered=0
    started=emu.getState().masterClock
end)
hook(0x746ea4,function()
    assert(bank==0x75 and entered==0)
    entered=1
end)
hook(0x746ee4,function()
    assert(bank==0x73 and entered==0)
    entered=2
end)
local function finish(hit)
    assert(started)
    local s=emu.getState()
    assert(s['cpu.sp']==0x1fff and s['cpu.x']==0xa55a and s['cpu.y']==0x5aa5)
    assert((s['cpu.ps']&0x30)==(hit and 0 or 0x20))
    local delta=s.masterClock-started
    if n<count then
        trace:write(string.format('%02X %04X %d %d %d %d\n',bank,at,mode,hit and 1 or 0,entered,delta))
    end
    clocks:write(string.char(delta%256,delta//256))
    out:write(hit and '1' or '0')
    n=n+1
    started=nil
end
hook(0xfa5c1c,function()finish(true)end)
hook(0xfa5b10,function()finish(false)end)

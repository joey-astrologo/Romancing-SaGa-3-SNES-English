-- Enter the real dispatcher on both sides of the high 55 range in every bank.
local out=assert(io.open(os.getenv("RS_OUT").."/routes.bin","wb"))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function write(addr,value)
    emu.write(addr,value%256,emu.memType.snesWorkRam)
end
local addresses={0xb8ff,0xb900,0xb901,0xb902,0xdc38,0xea6f,0xf158,0xfaef,0xfc3c,0xfc3d,0xfc3e,0xfc3f}
local modes={0,15,16,256}
local b,k,m,pending,entered=0,1,1,false,false
hook(0xc01c20,function()
    assert(not pending)
    if b==256 then
        out:close()
        emu.stop(0)
        return
    end
    local cursor=addresses[k]+1
    write(0x78,cursor)
    write(0x79,cursor//256)
    write(0x7a,b)
    write(0x8d,modes[m])
    write(0x8e,modes[m]//256)
    pending=true
    entered=false
end)
hook(0x67a1f0,function()
    assert(pending and b==0x55 and not entered)
    entered=true
end)
local function result(hit)
    local cpu=emu.getState()
    local intercept=b==0x55 and addresses[k]>=0xb900 and addresses[k]<0xfc3e and modes[m]<16
    assert(pending and entered==intercept)
    assert(cpu["cpu.sp"]==0x1fff and cpu["cpu.x"]==0xa55a and cpu["cpu.y"]==0x5aa5)
    assert((cpu["cpu.ps"] & 0x30)==(hit and 0 or 0x20))
    out:write(hit and "1" or "0")
    pending=false
    m=m+1
    if m>#modes then
        k,m=k+1,1
        if k>#addresses then b,k=b+1,1 end
    end
end
hook(0xfa5b10,function() result(false) end)
hook(0xfa5c1c,function() result(true) end)

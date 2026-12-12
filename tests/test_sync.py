import asyncio
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock, patch
import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "ipark_panel"))
import light_sync as ls

async def test():
    api = NS(version="Smart Home 2.0",features_list=[
        dict(name="light",quantity=2), dict(name="livinglight",quantity=5),
        dict(name="smartlight",quantity=1),dict(name="thermostat",quantity=3),
        dict(name="lobby",quantity=2)],
        read_due=Mock(return_value=True),_fetch_feature_status=AsyncMock(return_value=True))
    entry=NS(options={})
    sync=ls.LightSync(NS(data={"bestin":{"example":NS(api=api)}}),entry)
    with patch.object(ls,"monotonic") as clock:
        for t in range(0,30,5):
            clock.return_value=t
            await sync.tick(None)
        read=api._fetch_feature_status
        assert [c.args for c in read.await_args_list]==[("light",1),("light",2),("livinglight",1),("smartlight",1)]
        clock.return_value=30
        read.return_value=False
        await sync.tick(None)
        assert sync.due[("example","light",1)]==330
        clock.return_value=65
        entry.options["light_seconds"]=0
        await sync.tick(None)
        entry.options["light_seconds"]=15
        api.read_due.return_value=False
        await sync.tick(None)
        api.read_due.return_value=True
        sync.busy=True
        await sync.tick(None)
        sync.busy=False
        assert read.await_count==5
        await sync.tick(None)
        assert read.await_count==6 and read.await_args.args==("light",2)
        sync.stop()
        await sync.tick(None)
        assert read.await_count==6

if __name__=="__main__":
    asyncio.run(test())

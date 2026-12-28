"""Adapter to Hermes' native session interrupt RPC; run with Hermes' Python."""
import asyncio
import sys

from hermes_cli.gateway_client import connect_gateway


async def main():
    async with connect_gateway(sessions_only=True) as client:
        snapshot = await client.rpc('session.resume', session_id=sys.argv[1])
        await client.rpc('session.interrupt', session_id=snapshot['stored_session_id'],
                         execution_generation=snapshot['execution_generation'])


if __name__ == '__main__':
    asyncio.run(main())

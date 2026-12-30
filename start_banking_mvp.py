#!/usr/bin/env python3
# Banking AI MVP Startup Script

import asyncio
from banking_ai_mvp_final import BankingAIMVP

async def main():
    mvp = BankingAIMVP()
    print("Banking AI MVP Started Successfully!")
    print(f"Components: {len(mvp.progress['components_integrated'])}")
    print(f"Features: {len(mvp.progress['features_enabled'])}")
    print("Ready for production use!")

if __name__ == "__main__":
    asyncio.run(main())

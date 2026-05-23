from dotenv import load_dotenv
import os
load_dotenv(override=True)
import eptr2
from datetime import datetime

try:
    print("Testing with username:", os.environ.get("EPTR_USERNAME"))
    print("Password length:", len(os.environ.get("EPTR_PASSWORD", "")))
    
    # Try production first
    print("Trying Production Environment...")
    client = eptr2.EPTR2()
    today = datetime.now().strftime("%Y-%m-%d")
    mcp = client.mcp(start_date=today, end_date=today)
    print("SUCCESS on Production!")
except Exception as e:
    print("PROD FAILED:", str(e)[:100])
    try:
        # Try test environment just in case
        print("\nTrying Test Environment...")
        client = eptr2.EPTR2(is_test=True)
        mcp = client.mcp(start_date=today, end_date=today)
        print("SUCCESS on Test Env!")
    except Exception as e2:
        print("TEST FAILED:", str(e2)[:100])

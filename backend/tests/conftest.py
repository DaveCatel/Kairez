"""Keep event-flow tests isolated from the deployment connection."""
import os

os.environ["DATABASE_URL"] = os.environ.get("KAREZ_TEST_DATABASE_URL", "")

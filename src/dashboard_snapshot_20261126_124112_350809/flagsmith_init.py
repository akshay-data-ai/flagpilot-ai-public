from flagsmith import Flagsmith
from flagpilot_runtime import userdata

# Retrieve the environment key securely
environment_key = userdata.get(
    "FLAGSMITH_ENVIRONMENT_KEY"
)

# Initialize Flagsmith
flagsmith = Flagsmith(
    environment_key=environment_key,
    enable_events=True,
)

# Test the connection
flags = flagsmith.get_environment_flags()

print("Flagsmith connected successfully!")
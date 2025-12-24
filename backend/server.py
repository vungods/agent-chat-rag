import os

import uvicorn

if __name__ == "__main__":
    # Get configuration from environment variables
    # These are used by app.config.ConfigLoader
    app_name = os.getenv("APP", "chatbot")
    env_name = os.getenv("ENV", "local")

    print(f"🚀 Starting App: {app_name} | Environment: {env_name}")

    # Run uvicorn
    # Note: reloads are enabled for development
    uvicorn.run("app.main:app", host="0.0.0.0", port=8076, reload=True, log_level="info")

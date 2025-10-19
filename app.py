# pylint: disable=missing-module-docstring, missing-function-docstring, line-too-long, too-many-branches, too-many-return-statements, fixme

import os
from oppvest.app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False))

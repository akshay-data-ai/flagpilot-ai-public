
import os
from pathlib import Path


class EnvironmentSecrets:

    @staticmethod
    def get(name):

        allowed_names = {
            "GEMINI_API_KEY",
            "FLAGSMITH_ENVIRONMENT_KEY"
        }

        if name not in allowed_names:
            raise PermissionError(
                "Secret is not authorized."
            )

        value = os.environ.get(name)

        if not value:
            raise RuntimeError(
                f"Missing environment secret: {name}"
            )

        return value


userdata = EnvironmentSecrets()


def project_directory():

    default_path = Path(__file__).resolve().parent

    return Path(
        os.environ.get(
            "FLAGPILOT_PROJECT_DIR",
            str(default_path)
        )
    ).resolve()


def data_directory():

    return Path(
        os.environ.get(
            "FLAGPILOT_DATA_DIR",
            str(project_directory())
        )
    ).resolve()


def display(*objects, **kwargs):

    for obj in objects:

        print(
            "[DISPLAY]",
            type(obj).__name__
        )


class Markdown(str):
    pass

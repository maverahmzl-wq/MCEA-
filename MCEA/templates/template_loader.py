"""
templates/template_loader.py
------------------------------
Drives the splash screen progress bar. MCEA has no real "loading" work
to do (everything is bundled as plain Python), but importing each
template module here gives the splash screen genuine, meaningful steps
and keeps the startup sequence honest: the progress bar reflects real
module imports rather than an artificial timer.
"""

from importlib import import_module


class TemplateLoader:
    """Incrementally imports every template module, reporting progress
    back to the splash screen one step at a time."""

    # Each tuple is (status label shown to the user, module path to import).
    STEPS: list[tuple[str, str]] = [
        ("Loading Java templates...", "templates.java_templates"),
        ("Loading YAML templates...", "templates.yaml_templates"),
        ("Loading build system templates...", "templates.build_templates"),
        ("Loading documentation templates...", "templates.doc_templates"),
        ("Preparing project generator...", "core.project_generator"),
        ("Finalizing startup...", "ui.main_window"),
    ]

    def __init__(self):
        self._index = 0
        self._loaded_modules: dict[str, object] = {}

    def step(self) -> tuple[float, str, bool]:
        """Perform the next loading step.

        Returns a tuple of (progress_fraction, status_label, is_done).
        """
        if self._index >= len(self.STEPS):
            return 1.0, "Ready.", True

        label, module_path = self.STEPS[self._index]
        module = import_module(module_path)
        self._loaded_modules[module_path] = module

        self._index += 1
        progress = self._index / len(self.STEPS)
        is_done = self._index >= len(self.STEPS)
        return progress, label, is_done

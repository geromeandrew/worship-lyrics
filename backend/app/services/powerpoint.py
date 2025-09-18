import os
import tempfile
from typing import List

try:
    import win32com.client  # type: ignore
    HAS_COM = True
except Exception:
    HAS_COM = False


class PowerPointService:
    """
    Merge multiple PPTX files into a single PPTX.
    Prefers Windows COM automation (high fidelity). Requires Microsoft PowerPoint installed.
    """

    @staticmethod
    def merge_pptx(pptx_paths: List[str], output_path: str) -> str:
        if not pptx_paths:
            raise ValueError("No PPTX paths provided to merge.")

        if HAS_COM:
            return PowerPointService._merge_with_com(pptx_paths, output_path)
        else:
            raise RuntimeError(
                "PowerPoint COM automation not available. Install Microsoft PowerPoint and pywin32, or use a server with Windows UI."
            )

    @staticmethod
    def _merge_with_com(pptx_paths: List[str], output_path: str) -> str:
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        powerpoint.Visible = 1
        try:
            # Start with a temporary base presentation
            temp_dir = tempfile.mkdtemp()
            base_path = os.path.join(temp_dir, "base.pptx")
            pres = powerpoint.Presentations.Add()
            pres.SaveAs(base_path)

            for idx, path in enumerate(pptx_paths):
                # Insert slides from each presentation
                inserted = pres.Slides.InsertFromFile(path, pres.Slides.Count)
                # InsertFromFile returns number of slides inserted in some versions; ignore

            pres.SaveAs(output_path)
            return output_path
        finally:
            try:
                pres.Close()
            except Exception:
                pass
            powerpoint.Quit()

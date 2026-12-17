"""Open a one-slice synthetic series without a display or patient files."""
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from pydicom import Dataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, CTImageStorage, generate_uid

from demo import phantom
import matplotlib.pyplot as plt


class SeriesTests(unittest.TestCase):
    def test_single_slice(self):
        d = Dataset()
        d.file_meta = FileMetaDataset()
        d.file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
        d.SOPClassUID = CTImageStorage
        d.SOPInstanceUID = generate_uid()
        d.Modality = "CT"
        d.Rows = d.Columns = 256
        d.BitsAllocated = d.BitsStored = 16
        d.HighBit = 15
        d.PixelRepresentation = 0
        d.SamplesPerPixel = 1
        d.PhotometricInterpretation = "MONOCHROME2"
        d.RescaleSlope = 1
        d.RescaleIntercept = -1024
        d.PixelData = phantom().astype("<u2").tobytes()
        with TemporaryDirectory() as folder:
            d.save_as(Path(folder) / "slice.dcm", enforce_file_format=True)
            for script in ("TDM1.py", "TDM2.py", "TDM3_3-ROIS.py", "TDM3_7-ROIS.py"):
                with self.subTest(script=script), patch("easygui.diropenbox", return_value=folder) as dialog, patch.object(plt, "show"):
                    result = runpy.run_path(str(Path(__file__).with_name(script)), run_name="__main__")
                    dialog.assert_called_once()
                    self.assertEqual(result["index"], 0)
                    if script.startswith("TDM3"):
                        self.assertEqual(result["image_specifique"][0].min(), -1000)
                    if script == "TDM2.py":
                        self.assertEqual(result["images_hu"].max(), 850)
                    plt.close("all")

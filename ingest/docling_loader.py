# ingest/docling_loader.py
import os
from modelscope import snapshot_download
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (PdfPipelineOptions, RapidOcrOptions, smolvlm_picture_description)
from docling.document_converter import DocumentConverter, PdfFormatOption


class CustomDocumentLoader:
    """
    Docling loader configured to use RapidOCR with custom ONNX models.
    Converts a PDF into a Docling Document with OCR.
    """

    def __init__(self):
        self.image_placeholder = "[IMAGE]"
        self.page_break_placeholder = "[PAGE_BREAK]"
        self.converter = self._configure_ocr_converter()



    def process_document(self, pdf_path: str = None, n_pages : int = -1) -> str:
        """Process the PDF and return the text with image annotations."""
        document = self.convert(pdf_path)
        annotations = self._extract_image_annotations(document)
        text = document.export_to_markdown(
            image_placeholder=self.image_placeholder,
            page_break_placeholder=self.page_break_placeholder
        )
        text = self._replace_occurrences(text, self.image_placeholder, annotations)

        if n_pages == -1:
            return text
        
        return self.page_break_placeholder.join(text.split(self.page_break_placeholder)[:n_pages])  


    def convert(self, pdf_path: str = None):
        """Convert the PDF and return a Docling Document object"""
        conversion_result = self.converter.convert(pdf_path)
        return conversion_result.document

    @staticmethod
    def _extract_image_annotations(document) -> list[str]:
        """Extract text annotations from all images in the document."""
        annotations = []
        for picture in document.pictures:
            for annotation in picture.annotations:
                annotations.append(annotation.text)

        assert len(annotations) == len(document.pictures), "Number of annotations does not match number of pictures."

        return annotations
    

    @staticmethod
    def replace_occurrences(text: str, to_replace: str, replacements: str) -> str:
        """Replace occurrences of image placeholder with image description."""
        for replacement in replacements:
            if to_replace in text:
                text = text.replace(to_replace, replacement, 1)
            else:
                raise ValueError(f"'{to_replace}' not found in text for replacement ({replacement}).")
        return text
    

    @staticmethod
    def _configure_ocr_converter() -> DocumentConverter:
        """
        Configure Docling pipeline to use RapidOCR with ONNX models.
        Downloads RapidOCR models if needed.
        """

        # PDF pipeline options
        pipeline_options = PdfPipelineOptions(
            do_ocr=True,
            generate_page_images=True,
            images_scale=1.0, 
            do_picture_description=True,
            ocr_options = RapidOcrOptions(),
            picture_description_options=smolvlm_picture_description
        )

        # Document converter
        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )
        return converter
    
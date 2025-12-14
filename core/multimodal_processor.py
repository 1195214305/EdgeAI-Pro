"""
EdgeAI Pro - 多模态处理器
处理图像、文档等多种输入
"""
import io
import base64
from pathlib import Path
from typing import Optional, Union, List, Tuple
from PIL import Image


class ImageProcessor:
    """图像处理器"""

    @staticmethod
    def load_image(source: Union[str, Path, bytes, Image.Image]) -> Image.Image:
        """
        从多种来源加载图像

        Args:
            source: 图像路径、字节数据或 PIL Image

        Returns:
            PIL Image 对象
        """
        if isinstance(source, Image.Image):
            return source
        elif isinstance(source, (str, Path)):
            return Image.open(source)
        elif isinstance(source, bytes):
            return Image.open(io.BytesIO(source))
        else:
            raise ValueError(f"不支持的图像来源类型: {type(source)}")

    @staticmethod
    def resize_image(image: Image.Image, max_size: int = 1024) -> Image.Image:
        """
        调整图像大小，保持宽高比

        Args:
            image: PIL Image 对象
            max_size: 最大边长

        Returns:
            调整后的图像
        """
        width, height = image.size
        if max(width, height) <= max_size:
            return image

        if width > height:
            new_width = max_size
            new_height = int(height * (max_size / width))
        else:
            new_height = max_size
            new_width = int(width * (max_size / height))

        return image.resize((new_width, new_height), Image.Resampling.LANCZOS)

    @staticmethod
    def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
        """将图像转换为 base64 字符串"""
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        return base64.b64encode(buffer.getvalue()).decode()

    @staticmethod
    def base64_to_image(b64_string: str) -> Image.Image:
        """将 base64 字符串转换为图像"""
        image_data = base64.b64decode(b64_string)
        return Image.open(io.BytesIO(image_data))

    @staticmethod
    def get_image_info(image: Image.Image) -> dict:
        """获取图像信息"""
        return {
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "format": image.format,
        }


class DocumentProcessor:
    """文档处理器"""

    @staticmethod
    def read_pdf(file_path: Union[str, Path]) -> Tuple[str, List[Image.Image]]:
        """
        读取 PDF 文件

        Args:
            file_path: PDF 文件路径

        Returns:
            (文本内容, 页面图像列表)
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        text_content = ""
        images = []

        # 优先使用 PyMuPDF（可提取页面图像），若未安装则降级为 PyPDF2（仅提取文本）。
        try:
            import fitz  # type: ignore  # PyMuPDF
        except Exception:
            fitz = None

        if fitz is not None:
            try:
                doc = fitz.open(str(file_path))

                for page_num in range(len(doc)):
                    page = doc[page_num]

                    # 提取文本
                    text_content += f"\n--- 第 {page_num + 1} 页 ---\n"
                    text_content += page.get_text()

                    # 转换为图像
                    mat = fitz.Matrix(2, 2)  # 2x 缩放以提高清晰度
                    pix = page.get_pixmap(matrix=mat)
                    img_data = pix.tobytes("png")
                    image = Image.open(io.BytesIO(img_data))
                    images.append(image)

                doc.close()
            except Exception as e:
                raise Exception(f"读取 PDF 失败(PyMuPDF): {e}")

            return text_content, images

        # Fallback：PyPDF2（无页面转图能力）
        try:
            from PyPDF2 import PdfReader
        except ImportError:
            raise ImportError("读取 PDF 需要 pymupdf 或 PyPDF2，请先安装依赖。")

        try:
            with open(file_path, "rb") as f:
                reader = PdfReader(f)
                for page_num, page in enumerate(reader.pages):
                    text_content += f"\n--- 第 {page_num + 1} 页 ---\n"
                    try:
                        text_content += page.extract_text() or ""
                    except Exception:
                        pass
        except Exception as e:
            raise Exception(f"读取 PDF 失败(PyPDF2): {e}")

        return text_content, images

    @staticmethod
    def read_word(file_path: Union[str, Path]) -> str:
        """读取 Word 文档"""
        try:
            from docx import Document
        except ImportError:
            raise ImportError("请安装 python-docx: pip install python-docx")

        doc = Document(str(file_path))
        text = ""

        for para in doc.paragraphs:
            text += para.text + "\n"

        # 读取表格
        for table in doc.tables:
            text += "\n[表格]\n"
            for row in table.rows:
                row_text = " | ".join(cell.text for cell in row.cells)
                text += row_text + "\n"

        return text

    @staticmethod
    def read_excel(file_path: Union[str, Path]) -> str:
        """读取 Excel 文件"""
        try:
            import pandas as pd
        except ImportError:
            raise ImportError("请安装 pandas 和 openpyxl: pip install pandas openpyxl")

        # 读取所有工作表
        excel_file = pd.ExcelFile(str(file_path))
        text = ""

        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            text += f"\n--- 工作表: {sheet_name} ---\n"
            text += df.to_string() + "\n"

        return text

    @staticmethod
    def read_text(file_path: Union[str, Path]) -> str:
        """读取文本文件"""
        file_path = Path(file_path)
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16', 'latin-1']

        for encoding in encodings:
            try:
                return file_path.read_text(encoding=encoding)
            except UnicodeDecodeError:
                continue

        raise ValueError(f"无法解码文件: {file_path}")

    @staticmethod
    def read_pptx(file_path: Union[str, Path]) -> str:
        """读取 PowerPoint 文件"""
        try:
            from pptx import Presentation
        except ImportError:
            raise ImportError("请安装 python-pptx: pip install python-pptx")

        prs = Presentation(str(file_path))
        text = ""

        for i, slide in enumerate(prs.slides):
            text += f"\n--- 幻灯片 {i + 1} ---\n"
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"

        return text

    @classmethod
    def read_document(cls, file_path: Union[str, Path]) -> Tuple[str, Optional[List[Image.Image]]]:
        """
        智能读取文档

        Args:
            file_path: 文档路径

        Returns:
            (文本内容, 图像列表或 None)
        """
        file_path = Path(file_path)
        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            return cls.read_pdf(file_path)
        elif suffix in [".docx", ".doc"]:
            return cls.read_word(file_path), None
        elif suffix in [".xlsx", ".xls"]:
            return cls.read_excel(file_path), None
        elif suffix in [".pptx", ".ppt"]:
            return cls.read_pptx(file_path), None
        elif suffix in [".txt", ".md", ".json", ".csv", ".xml", ".html"]:
            return cls.read_text(file_path), None
        else:
            raise ValueError(f"不支持的文件格式: {suffix}")


class MultimodalProcessor:
    """多模态处理器 - 统一接口"""

    def __init__(self):
        self.image_processor = ImageProcessor()
        self.document_processor = DocumentProcessor()

    def process_image(self, image_source: Union[str, Path, bytes, Image.Image],
                      resize: bool = True, max_size: int = 1024) -> Image.Image:
        """处理图像输入"""
        image = self.image_processor.load_image(image_source)

        if resize:
            image = self.image_processor.resize_image(image, max_size)

        return image

    def process_document(self, file_path: Union[str, Path]) -> dict:
        """
        处理文档输入

        Returns:
            {
                "text": 文本内容,
                "images": 图像列表 (如 PDF),
                "file_type": 文件类型
            }
        """
        file_path = Path(file_path)
        text, images = self.document_processor.read_document(file_path)

        return {
            "text": text,
            "images": images,
            "file_type": file_path.suffix.lower(),
            "file_name": file_path.name
        }

    def prepare_input(self, text: str = None, image: Image.Image = None,
                      file_path: Union[str, Path] = None) -> dict:
        """
        准备模型输入

        Args:
            text: 文本输入
            image: 图像输入
            file_path: 文档文件路径

        Returns:
            准备好的输入字典
        """
        result = {
            "text": text or "",
            "image": None,
            "document_text": None,
            "document_images": None,
        }

        # 处理图像
        if image is not None:
            result["image"] = self.process_image(image)

        # 处理文档
        if file_path is not None:
            doc_result = self.process_document(file_path)
            result["document_text"] = doc_result["text"]
            result["document_images"] = doc_result["images"]

            # 如果没有直接的图像输入，但文档有图像，使用文档的第一页
            if result["image"] is None and doc_result["images"]:
                result["image"] = doc_result["images"][0]

        return result


# 创建全局实例
_processor = MultimodalProcessor()


def get_processor() -> MultimodalProcessor:
    """获取多模态处理器实例"""
    return _processor


if __name__ == "__main__":
    # 测试
    processor = get_processor()

    # 测试图像处理
    print("多模态处理器已就绪")

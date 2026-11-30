# PLOS ONE 投稿文件使用说明

本包装配为 Research Article 初投稿件。请按下列顺序在 [Editorial Manager](https://www.editorialmanager.com/pone/) 选取文件。

1. 在 01_Manuscript 选一个主稿版本。LaTeX 路线上传 Manuscript.pdf，Word 路线上传 Manuscript.docx。两版均包含正文、编号参考文献、四张原生表格及相应图注和 Supporting Information 说明。
2. 在 02_Cover_Letter 上传 Cover_Letter.docx。投稿信为一页。
3. 在 03_Figures 逐件上传 Fig1.tif 至 Fig6.tif。
4. 在 04_Supporting_Information 逐件上传 S1_fig.pdf 至 S7_fig.pdf、S1_table.pdf 至 S3_table.pdf、S4_table.xlsx、S1_Text.pdf 及 S1_dataset.zip。S1 Dataset 包含原结果文件、复算代码和补充回归诊断。
5. 可选展示图上传 05_Optional 内的 StrikingImage.tif。

Author_Reference 内的投稿填写单包含可复制的声明和待作者填写字段。LaTeX_Source.zip 是编辑用源码。Manuscript_Reading.pdf 在主稿后附有六张本次提交的主图，供阅读全文和审阅图片。

## 投稿前需要作者确认的字段

- 通讯作者 ORCID、其余两位作者邮箱、当前作者贡献和全体作者对本次投稿的批准。
- 基金 6026331014K 的受资助人已确认为 ZL，资助方角色待作者确认。
- 是否与 PLOS 有过与本文相关的沟通，以及是否有需回避的审稿人。建议学术编辑字段留空。

## 期刊官方要求

- [主稿、标题页、声明和投稿信](https://journals.plos.org/plosone/s/submission-guidelines)
- [LaTeX](https://journals.plos.org/plosone/s/latex)
- [主图](https://journals.plos.org/plosone/s/figures)
- [表格](https://journals.plos.org/plosone/s/tables)
- [补充文件](https://journals.plos.org/plosone/s/supporting-information)
- [数据政策](https://journals.plos.org/plosone/s/data-availability)

## 重建投稿包

从仓库根目录运行下列命令。准备官方 PLOS LaTeX 模板 ZIP、Pandoc、Tectonic，以及带 python-docx、Pillow、pypdf、pypdfium2 和 ReportLab 的 Python。Word 附件在 Windows 上通过 Microsoft Word 转为 PDF，在其他平台上通过 LibreOffice 转为 PDF。

~~~text
python scripts/16_build_plos.py --template PATH/TO/PLOS_latex_template.zip --pandoc PATH/TO/pandoc --tectonic PATH/TO/tectonic --scratch PATH/TO/SCRATCH --out PATH/TO/NEW_SUBMISSION
~~~

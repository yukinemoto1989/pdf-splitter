import flet as ft
import fitz  # PyMuPDF
import os

def main(page: ft.Page):

    APP_NAME = "PDF SPLITTER"
    APP_VERSION = "1.0.0"

    page.title = APP_NAME + " " + APP_VERSION
    page.window.width = 600
    page.window.height = 480
    page.window.min_width = 600
    page.window.min_height = 480
    page.window.max_width = 600
    page.window.max_height = 480

    # 状態表示
    progress_bar = ft.ProgressBar(width=260, visible=False)

    selected_pdf_path = None
    selected_output_dir = None

    def on_file_selected(e: ft.FilePickerResultEvent):
        nonlocal selected_pdf_path
        if e.files:
            selected_pdf_path = e.files[0].path
            file_button_text.value = f"選択されたPDF: {os.path.basename(selected_pdf_path)}"
            file_button_dir.value = f"選択されたPDF: {os.path.dirname(selected_pdf_path)}"
            file_button_dir.color = ft.colors.BLUE
        else:
            file_button_dir.value = f"PDFファイルの選択がキャンセルされました。"
            file_button_dir.color = ft.colors.RED
            file_button_text.value = ""
            selected_pdf_path = None
        page.update()

    def on_folder_selected(e: ft.FilePickerResultEvent):
        nonlocal selected_output_dir
        if e.path:
            selected_output_dir = e.path
            folder_button_dir.value = f"保存先: {selected_output_dir}"
            folder_button_dir.color = ft.colors.BLUE
        else:
            folder_button_dir.value = f"保存先の選択がキャンセルされました。"
            folder_button_dir.color = ft.colors.RED
            selected_output_dir = None
        page.update()

    def on_convert_click(e):
        nonlocal selected_output_dir

        if not selected_pdf_path:
            status_text.value = "PDFファイルを選択してください。"
            status_text.color = ft.colors.RED
            page.update()
            return

        # 保存先が未指定ならPDFのフォルダに設定
        if not selected_output_dir:
            selected_output_dir = os.path.dirname(selected_pdf_path)

        try:
            doc = fitz.open(selected_pdf_path)
            base_name = os.path.splitext(os.path.basename(selected_pdf_path))[0]
            total_pages = len(doc)

            progress_bar.visible = True
            progress_bar.value = 0.0
            page.update()

            for i, page_obj in enumerate(doc):

                new_doc = fitz.open()
                new_doc.insert_pdf(doc, from_page=i, to_page=i)
                output_path = os.path.join(selected_output_dir, f"{base_name}_page_{i+1}.pdf")
                new_doc.save(output_path)

                progress_bar.value = (i + 1) / total_pages
                status_text.value = f"{i+1}/{total_pages}ページ変換中..."
                status_text.color = ft.colors.BLACK
                page.update()

            status_text.value = f"{total_pages}ページの画像保存が完了しました。\n保存先: {selected_output_dir}"
        except Exception as ex:
            status_text.value = f"エラー: {ex}"
            status_text.color = ft.colors.RED

        progress_bar.visible = False
        page.update()

    
    # ウィジェットの定義
    root_dir = os.path.dirname(os.path.abspath(__file__))
    page.window.icon = os.path.join(root_dir, "pdf_to_singlejpg.ico")

    file_picker = ft.FilePicker(on_result=on_file_selected)
    folder_picker = ft.FilePicker(on_result=on_folder_selected)

    file_button = ft.ElevatedButton("PDFを選択", icon=ft.icons.UPLOAD_FILE,on_click=lambda _: file_picker.pick_files(allowed_extensions=["pdf"]))
    file_button_text = ft.Text("", size=14)
    file_button_dir = ft.TextField(label="選択したPDFファイルの場所",read_only=True,expand=True, value="PDFファイルを選択してください。")

    folder_button = ft.ElevatedButton("保存先を選択", icon=ft.icons.SAVE,on_click=lambda _: folder_picker.get_directory_path())
    folder_button_text = ft.Text("保存先フォルダを選択してください", size=14)
    folder_button_dir = ft.TextField(label="選択した保存先フォルダ",read_only=True,expand=True, value="保存先フォルダを選択してください。")
    
    convert_button = ft.ElevatedButton("変換開始", on_click=on_convert_click)

    status_text = ft.Text("", size=14)

    page.overlay.extend([file_picker, folder_picker])

    page.add(
        ft.Row(
                [
                    file_button,
                    file_button_text,
                ],
            ),
        ft.Row(
                [
                    file_button_dir
                ],
            ),
        ft.Row(
                [
                    folder_button,
                ],
            ),
        ft.Row(
                [
                    folder_button_dir
                ],
            ),
        ft.Row(
                [
                    convert_button,status_text
                ],
            ),
        ft.Row(
                [
                    progress_bar,
                ],
            ),
    )

ft.app(target=main)
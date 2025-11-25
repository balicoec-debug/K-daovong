# Ứng dụng tính độ chặt nền cát, đất đắp bằng phương pháp dao vòng

Ứng dụng Streamlit hỗ trợ hiện trường xác định độ chặt nền cát, đất đắp bằng phương pháp dao vòng (tham khảo tiêu chuẩn TCVN 12791:2020 và  22TCN02-71). Công cụ giúp nhập dữ liệu thử nghiệm, tự động tính γ ướt/γ khô, độ chặt K và so sánh với yêu cầu nghiệm thu.

## Tính năng chính

- Form nhập số liệu Proctor và hiện trường để tính nhanh γ khô và độ chặt K.
- Expander hỗ trợ tính γ ướt từ khối lượng dao vòng và thể tích đã biết.
- Expander hỗ trợ tính độ ẩm tự nhiên từ cân mẫu ẩm/khô, đồng bộ trực tiếp với form chính.
- Bảng kết quả chi tiết, tự động đánh giá đạt/không đạt kèm khuyến nghị đảm bảo chất lượng.

## Yêu cầu hệ thống

- Python 3.10+
- Streamlit 1.37+ (được khai báo trong `requirements.txt`)

## Cài đặt

```bash
pip install -r requirements.txt
```

## Chạy ứng dụng

```bash
streamlit run app.py
```

Sau khi chạy, mở trình duyệt tới địa chỉ `http://localhost:8501` (hoặc URL mà Streamlit hiển thị) để thao tác.

## Quy trình sử dụng gợi ý

1. Nhập γ ướt và độ ẩm tự nhiên. Có thể dùng các expander hỗ trợ để tính toán tự động.
2. Cập nhật γ khô lớn nhất từ thí nghiệm Proctor và đặt mức K yêu cầu theo hồ sơ thiết kế.
3. Nhấn **Tính toán** để nhận γ khô thực đo, độ chặt K và đánh giá đạt/không đạt.
4. Xem bảng thông số và phần khuyến nghị để điều chỉnh quy trình đầm, ghi chép vào biên bản nghiệm thu.

## Cấu trúc dự án

```
├── app.py            # Toàn bộ logic và giao diện Streamlit
├── requirements.txt  # Danh sách phụ thuộc cần cài
└── README.md         # Hướng dẫn sử dụng
```

## Lưu ý

- Ứng dụng mang tính hỗ trợ, người dùng cần kiểm tra lại kết quả trước khi lập hồ sơ nghiệm thu chính thức.
- Các giá trị mặc định chỉ nhằm minh họa; thay đổi theo số liệu thực tế của bạn.

## 🤝 Đóng góp

Mọi đóng góp đều được chào đón! Vui lòng:
Gọi cho Mr Tuấn - 0946.135.156



## 👨‍💻 Tác giả

Made with ❤️ by Mr Tuấn - Công ty Tứ Hữu
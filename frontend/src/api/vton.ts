import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v2';

export interface VTONResponse {
    result_url: string;
    message: string;
}

export const tryOnProduct = async (
    userImage: File,
    productImageUrl: string,
    description: string = "A person wearing this cloth",
    category: string = "upper_body"
): Promise<VTONResponse> => {
    const formData = new FormData();
    formData.append('user_image', userImage);
    formData.append('product_image_url', productImageUrl);
    formData.append('description', description);
    formData.append('category', category);

    const response = await axios.post<VTONResponse>(`${API_BASE_URL}/try-on`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    return response.data;
};

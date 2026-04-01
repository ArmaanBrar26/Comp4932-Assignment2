# Implement a simplified JPEG decoder

# Step 1: Decode the 64-vector from the RLC sequence
import math
import matplotlib.pyplot as plt


def decodeRLC():
    dc_value = -26
    rlc = [ (0, -3), (1, -3), (0, -2), (0, -6), (0, 2), (0, -4), (0, 1),
            (0, -3), (0, 1), (0, 1), (0, 5), (0, 1), (0, 2), (0, -1),
            (0, 2), (5, -1), (0, -1), (0, 0)]

    vector_64 = [dc_value]

    # Loop through AC pairs to add necessary amounts of zeros
    for run_length, value in rlc:
        if (run_length, value) == (0, 0):  
            vector_64.extend([0] * (64 - len(vector_64)))
            break
        vector_64.extend([0] * run_length)
        vector_64.append(value)

    # Ensure the vector is exactly 64 elements long
    if len(vector_64) < 64:
        vector_64.extend([0] * (64 - len(vector_64)))

    return vector_64

# Step 2: Reconstruct the 8x8 block from the 64-vector using zig-zag scan
def zigzagScan(vector_64):
    zigzag_indices = [
        [0, 1, 5, 6, 14, 15, 27, 28],
        [2, 4, 7, 13, 16, 26, 29, 42],
        [3, 8, 12, 17, 25, 30, 41, 43],
        [9, 11, 18, 24, 31, 40, 44, 53],
        [10, 19, 23, 32, 39, 45, 52, 54],
        [20, 22, 33, 38, 46, 51, 55, 60],
        [21, 34, 37, 47, 50, 56, 59, 61],
        [35, 36, 48, 49, 57, 58, 62, 63],
    ]

    matrix_8x8 = [[0 for _ in range(8)] for _ in range(8)]
    for i in range(8):
        for j in range(8):
            index = zigzag_indices[i][j]
            matrix_8x8[i][j] = vector_64[index]
    return matrix_8x8

# Step 3: Multiply by the luminance quantization table
def dequantize(matrix_8x8):
    quantization_table = [
        [16, 11, 10, 16, 24, 40, 51, 61],
        [12, 12, 14, 19, 26, 58, 60, 55],
        [14, 13, 16, 24, 40, 57, 69, 56],
        [14, 17, 22, 29, 51, 87, 80, 62],
        [18, 22, 37, 56, 68,109,103,77],
        [24,35 ,55 ,64 ,81 ,104 ,113 ,92],
        [49 ,64 ,78 ,87 ,103 ,121 ,120 ,101],
        [72 ,92 ,95 ,98 ,112 ,100 ,103 ,99]
    ]

    for i in range(8):
        for j in range(8):
            matrix_8x8[i][j] *= quantization_table[i][j]
    return matrix_8x8

# Step 4: Perform a 2D IDCT
def idct2D(matrix_8x8):
    temp_table = [[0 for _ in range(8)] for _ in range(8)]
    for i in range(8):
        for j in range(8):
            sum = 0.0
            for u in range(8):
                for v in range(8):
                    cu = math.sqrt(2)/2 if u == 0 else 1.0
                    cv = math.sqrt(2)/2 if v == 0 else 1.0

                    cos_i = math.cos((2*i + 1) * u * math.pi / 16)
                    cos_j = math.cos((2*j + 1) * v * math.pi / 16)
                    
                    sum += (cu *cv / 4.0) * matrix_8x8[u][v] * cos_i * cos_j

            temp_table[i][j] = round(sum)

    return temp_table

# step 5: Add 128 to each entry to scale it back to 0-255 range
def add128(matrix_8x8):
    for i in range(8):
        for j in range(8):
            matrix_8x8[i][j] += 128
    return matrix_8x8

original_matrix = [
        52, 55, 61, 66, 70, 61, 64, 73,
        63, 59, 55, 90, 109, 85, 69, 72,
        62, 59, 68, 113, 144, 104, 66, 73,
        63, 58, 71, 122, 154, 106, 70, 69,
        67, 61, 68, 104, 126, 88, 68, 70,
        79, 65, 60, 70, 77, 68, 58, 75,
        85, 71, 64, 59, 55, 61, 65, 83,
        87, 79, 69, 68, 65, 76, 78, 94  
    ]

# Bonus: Display the decoded 8 × 8 image and following original image. Visually compare them. 
def displayImages(original_matrix, reconstructed_matrix):
    # Set up the figure and axes
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))

    original_matrix = [original_matrix[i:i+8] for i in range(0, 64, 8)]

    # Display reconstructed image
    axes[0].imshow(reconstructed_matrix, cmap='gray', vmin=0, vmax=255)
    axes[0].set_title('Reconstructed 8x8 Image')
    axes[0].axis('off')

    # Display original image
    axes[1].imshow(original_matrix, cmap='gray', vmin=0, vmax=255)
    axes[1].set_title('Original 8x8 Image')
    axes[1].axis('off')

    # Display reconstructed matrix values underneath the image

    plt.tight_layout()
    plt.show()

#testing
if __name__ == "__main__":
    
    vector_64 = decodeRLC()
   # print("Decoded 64-vector:", vector_64)
    matrix_8x8 = zigzagScan(vector_64)
   # print("8x8 block after zig-zag scan:", matrix_8x8)
    matrix_8x8 = dequantize(matrix_8x8)
   # print("After dequantization:", matrix_8x8)
    matrix_8x8 = idct2D(matrix_8x8)
    print("Reconstructed 8x8 block:", matrix_8x8)
    matrix_8x8 = add128(matrix_8x8)
    print("After adding 128:", matrix_8x8)
    displayImages(original_matrix, matrix_8x8)


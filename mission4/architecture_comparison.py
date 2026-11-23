
"""Mission 4: Compare neural network widths for ESP32-S3 feasibility."""

WIDTHS = [32, 128, 256, 512, 2048]

SRAM_LIMIT = 300 * 1024
PSRAM_LIMIT = 8 * 1024 * 1024


def calculate_model_size(width):
    """Calculate storage, activations and compute for 5 -> w -> w -> 1."""

    params = width**2 + 8 * width + 1
    macs = width**2 + 6 * width

    # Weights and biases
    bytes_f32 = params * 4
    bytes_int8 = params

    # Input (5), two hidden layers (w each), output (1).
    activation_elements = 5 + 2 * width + 1
    activation_bytes_f32 = activation_elements * 4
    activation_bytes_int8 = activation_elements

    return {
        "width": width,
        "params": params,
        "bytes_f32": bytes_f32,
        "bytes_int8": bytes_int8,
        "activation_bytes_f32": activation_bytes_f32,
        "activation_bytes_int8": activation_bytes_int8,
        "macs": macs,
        "fits_300kb_sram_f32": (
            bytes_f32 + activation_bytes_f32 <= SRAM_LIMIT
        ),
        "fits_300kb_sram_int8": (
            bytes_int8 + activation_bytes_int8 <= SRAM_LIMIT
        ),
        "fits_8mb_psram_f32": (
            bytes_f32 + activation_bytes_f32 <= PSRAM_LIMIT
        ),
        "fits_8mb_psram_int8": (
            bytes_int8 + activation_bytes_int8 <= PSRAM_LIMIT
        ),
    }


if __name__ == "__main__":
    print(
        f"{'Width':>6} {'Params':>12} {'F32 B':>12} "
        f"{'INT8 B':>12} {'MACs':>12} "
        f"{'SRAM F32':>10} {'SRAM INT8':>10} "
        f"{'PSRAM F32':>10} {'PSRAM INT8':>10}"
    )
    print("-" * 105)

    for width in WIDTHS:
        result = calculate_model_size(width)

        print(
            f"{width:>6} "
            f"{result['params']:>12,} "
            f"{result['bytes_f32']:>12,} "
            f"{result['bytes_int8']:>12,} "
            f"{result['macs']:>12,} "
            f"{str(result['fits_300kb_sram_f32']):>10} "
            f"{str(result['fits_300kb_sram_int8']):>10} "
            f"{str(result['fits_8mb_psram_f32']):>10} "
            f"{str(result['fits_8mb_psram_int8']):>10}"
        )

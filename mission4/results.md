# Mission 4 – Edge AI Feasibility

## 1. Introduction

Mission 4 evaluates whether the trained battery-life prediction neural network can operate directly on an ESP32-S3 device. The analysis considers model storage, activation memory, computational complexity, execution time and the trade-offs between edge and cloud inference.

The ESP32-S3 provides approximately 512 KB SRAM, of which around 300 KB is considered available for the application, along with 8 MB PSRAM and 16 MB flash.

## 2. Model Memory Requirements

The neural network architecture is:

**5 → w → w → 1**

The number of trainable parameters is:

\[
P(w)=5w+w^2+w+2w+1
\]

\[
P(w)=w^2+8w+1
\]

Float32 storage requires four bytes per parameter, whereas INT8 storage requires one byte.

\[
M_{F32}=4P(w)
\]

\[
M_{INT8}=P(w)
\]

The multiply-accumulate operations (MACs) required for one forward pass are:

\[
MACs=5w+w^2+w=w^2+6w
\]

### Architecture Comparison

| Width | Parameters | Float32 (bytes) | INT8 (bytes) | MACs |
|---:|---:|---:|---:|---:|
| 32 | 1,281 | 5,124 | 1,281 | 1,216 |
| 128 | 17,409 | 69,636 | 17,409 | 17,152 |
| 256 | 67,585 | 270,340 | 67,585 | 67,072 |
| 512 | 266,241 | 1,064,964 | 266,241 | 265,216 |
| 2048 | 4,210,689 | 16,842,756 | 4,210,689 | 4,206,592 |

The selected architecture, with a hidden-layer width of 32, contains 1,281 trainable parameters and requires only 5,124 bytes of Float32 weight storage.

## 3. SRAM and PSRAM Feasibility

The usable SRAM budget is approximately 300 KB (307,200 bytes), while PSRAM provides 8 MB (8,388,608 bytes).

| Width | SRAM Float32 | SRAM INT8 | PSRAM Float32 | PSRAM INT8 |
|---:|:---:|:---:|:---:|:---:|
| 32 | Yes | Yes | Yes | Yes |
| 128 | Yes | Yes | Yes | Yes |
| 256 | Yes | Yes | Yes | Yes |
| 512 | No | Yes | Yes | Yes |
| 2048 | No | No | No | Yes |

**Note:** These feasibility checks include model weights and biases together with the calculated activation buffers. They exclude runtime stack, heap, communication buffers and other firmware overhead.

The largest width that fits within the 300 KB weight-storage budget is:

- **Float32:** Width 273, requiring 306,856 bytes. Width 274 exceeds the limit.
- **INT8:** Width 550, requiring 306,901 bytes. Width 551 exceeds the limit.

These cutoff calculations consider weights and biases only, rather than the complete application memory footprint.

INT8 representation significantly reduces storage requirements and allows larger models to fit within the same memory budget. However, INT8 storage figures are theoretical estimates; the current ESP32 implementation uses Float32 parameters.

## 4. Activation Memory Requirements

During inference, the implementation stores the input features, two hidden-layer activation arrays and the output.

For Float32 activations:

\[
A(w)=(5+2w+1)\times4
\]

| Width | Activation Memory |
|---:|---:|
| 32 | 280 bytes |
| 128 | 1,048 bytes |
| 256 | 2,072 bytes |
| 512 | 4,120 bytes |
| 2048 | 16,408 bytes |

These values represent the total working activation buffers, including the input, both hidden layers and output.

Activation memory is considerably smaller than weight storage for the evaluated architectures. However, the complete application must also account for the runtime stack, heap, communication buffers and other firmware components.

## 5. ESP32-S3 Inference Execution Time

The ESP32-S3 operates at approximately 240 MHz.

The deployed 5 → 32 → 32 → 1 model was benchmarked using 100,000 repeated inference iterations on the physical ESP32-S3 board.

| Metric | Measured Value |
|---|---:|
| Benchmark iterations | 100,000 |
| Total execution time | 3,703,903 microseconds |
| Average time per iteration | 37.0390 microseconds |
| Processor frequency | 240 MHz |

The benchmark varies the battery-voltage input slightly between iterations and accumulates the predictions in a checksum to prevent redundant calculations from being eliminated by compiler optimisation.

The measured time includes loop execution, input updates and checksum accumulation. Therefore, 37.0390 microseconds represents an approximate per-iteration inference benchmark rather than an isolated measurement of neural-network computation.

### Edge and Cloud Prediction Consistency

The same input readings were supplied to the ESP32-S3 implementation and the cloud prediction API to verify that both implementations produce consistent results.

| Input Feature | Value |
|---|---:|
| Battery voltage | 3.8 V |
| Temperature | 28°C |
| Rings per day | 8 |
| Wi-Fi RSSI | -65 dBm |
| Device age | 18 months |

| Platform | Predicted Battery Life |
|---|---:|
| ESP32-S3 | 128.88 days |
| Cloud Prediction API | 128.88 days |

Both implementations produced the same prediction for this test input, demonstrating consistency between the edge implementation and the cloud prediction model.

## 6. Edge Inference versus Cloud Inference

Two deployment approaches are possible.

**Edge Inference:** The trained model runs directly on the ESP32-S3.

**Advantages:**
- Low prediction latency without depending on a network request.
- User and device readings remain locally on the device.
- No recurring server inference cost.
- Predictions continue to work when Wi-Fi is unavailable.

**Limitations:**
- Constrained memory and processing resources.
- Model updates require firmware or model deployment updates.
- Larger models may require external memory or quantisation.

**Cloud Inference:** The ESP32-S3 sends sensor readings to the prediction API hosted on a server.

**Advantages:**
- Larger models can be deployed without being constrained by the microcontroller's memory.
- Centralised model updates and maintenance.
- Easier integration with monitoring and data analytics systems.

**Limitations:**
- Network latency increases prediction time.
- Requires Wi-Fi and server availability.
- Sensor readings must be transmitted to an external service.
- Ongoing hosting and network costs.

### Deployment Decision

For the battery-life prediction model, edge inference is a suitable deployment choice. The selected 5 → 32 → 32 → 1 model requires only 5,124 bytes of Float32 weights and biases and has demonstrated an approximate 37.0390-microsecond per-iteration benchmark on the ESP32-S3.

Local inference avoids network dependency, protects device readings from unnecessary transmission and allows predictions to continue when Wi-Fi is unavailable.

Cloud inference remains useful for centralised analytics, model retraining and managing predictions across multiple devices. A hybrid architecture could therefore use edge inference for immediate predictions and cloud services for periodic monitoring and model updates.

## 7. Implementation Notes

- The deployed ESP32-S3 implementation uses Float32 weights and biases.
- INT8 memory figures represent theoretical storage estimates; INT8 quantisation and inference have not been implemented.
- SRAM and PSRAM feasibility calculations include weights, biases and activation buffers, but exclude runtime overhead, stack, heap and other firmware allocations.
- The exact SRAM cutoff calculations consider weights and biases only.
- The measured inference benchmark includes loop execution, input updates and checksum accumulation.
- The edge and cloud prediction consistency test produced matching results for the specified input readings.

## 8. Conclusion

The feasibility analysis demonstrates that the selected neural network is small enough to run directly on the ESP32-S3. Its weight storage, activation memory and measured execution time support deployment on the edge device.

The hardware benchmark recorded an average of approximately 37.0390 microseconds per iteration over 100,000 iterations. Additionally, the ESP32-S3 and cloud API produced matching predictions for the same test input.

INT8 representation offers additional storage efficiency for larger architectures, although the current ESP32 implementation uses Float32 parameters. Overall, the results support edge inference as the primary deployment approach for the selected battery-life prediction model, with cloud services remaining useful for centralised monitoring and model management.
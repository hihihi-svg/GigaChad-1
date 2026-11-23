
#include <Arduino.h>
#include "../model_weights.h"

// ReLU activation
float relu(float x) {
  return x > 0.0f ? x : 0.0f;
}

// Run the trained neural network
float predictBatteryLife(const float input[5]) {

  float x[5];

  // Step 1: Normalize inputs using training statistics
  for (int i = 0; i < 5; i++) {
    x[i] = (input[i] - INPUT_MEAN[i]) / INPUT_STD[i];
  }

  float h1[32];
  float h2[32];

  // Step 2: First hidden layer (5 -> 32) + ReLU
  for (int i = 0; i < 32; i++) {
    float sum = BIAS1[i];

    for (int j = 0; j < 5; j++) {
      sum += W1[i][j] * x[j];
    }

    h1[i] = relu(sum);
  }

  // Step 3: Second hidden layer (32 -> 32) + ReLU
  for (int i = 0; i < 32; i++) {
    float sum = BIAS2[i];

    for (int j = 0; j < 32; j++) {
      sum += W2[i][j] * h1[j];
    }

    h2[i] = relu(sum);
  }

  // Step 4: Output layer (32 -> 1), linear activation
  float output = BIAS3[0];

  for (int j = 0; j < 32; j++) {
    output += W3[0][j] * h2[j];
  }

  // Match the API's non-negative prediction clipping
  return output > 0.0f ? output : 0.0f;
}

void setup() {

  Serial.begin(115200);
  delay(1500);

  Serial.println();
  Serial.println("================================");
  Serial.println(" ESP32-S3 Battery Life Inference");
  Serial.println("================================");

  Serial.println("Architecture: 5 -> 32 -> 32 -> 1");
  Serial.println("Activation: ReLU + ReLU + Linear");
  Serial.println("Processor frequency: 240 MHz");

  // Feature order:
  // battery_v, temp_c, rings_per_day, wifi_rssi_dbm, age_months

  float input[5] = {
    3.8f,
    28.0f,
    8.0f,
    -65.0f,
    18.0f
  };

  Serial.println("\nInput readings:");

  Serial.print("Battery voltage: ");
  Serial.println(input[0]);

  Serial.print("Temperature: ");
  Serial.println(input[1]);

  Serial.print("Rings per day: ");
  Serial.println(input[2]);

  Serial.print("WiFi RSSI: ");
  Serial.println(input[3]);

  Serial.print("Device age: ");
  Serial.println(input[4]);

  // Warm-up inference
  float prediction = predictBatteryLife(input);

  // ------------------------------------------------
  // Benchmark repeated inference
  // ------------------------------------------------

  const int repetitions = 100000;

  float checksum = 0.0f;

  uint32_t start = micros();

  for (int i = 0; i < repetitions; i++) {

    // Slightly vary battery voltage between iterations
    // to prevent redundant constant-input calculations.
    input[0] = 3.8f + (i % 100) * 0.0001f;

    prediction = predictBatteryLife(input);

    // Accumulate results so every prediction is used.
    checksum += prediction;
  }

  uint32_t elapsed = micros() - start;

  float averageTime = (float)elapsed / repetitions;

  // ------------------------------------------------
  // Display results
  // ------------------------------------------------

  Serial.println("\n========== RESULTS ==========");

  Serial.print("Predicted battery life: ");
  Serial.print(prediction, 2);
  Serial.println(" days");

  Serial.print("Total inference time (100000 runs): ");
  Serial.print(elapsed);
  Serial.println(" microseconds");

  Serial.print("Average inference time: ");
  Serial.print(averageTime, 4);
  Serial.println(" microseconds");

  Serial.print("Checksum: ");
  Serial.println(checksum, 2);

  Serial.println("=============================");
  Serial.println("Inference test complete.");
}

void loop() {
  delay(1000);
}

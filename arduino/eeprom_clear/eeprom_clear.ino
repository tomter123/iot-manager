/*
 * EEPROM Clear Utility
 * 
 * Upload this sketch to ESP32 to clear all EEPROM data
 * After clearing, re-upload your main sketch
 */

#include <EEPROM.h>

#define EEPROM_SIZE 512

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n=== EEPROM CLEAR UTILITY ===");
  Serial.println("Clearing EEPROM...");
  
  EEPROM.begin(EEPROM_SIZE);
  
  // Write 0 to all EEPROM addresses
  for (int i = 0; i < EEPROM_SIZE; i++) {
    EEPROM.write(i, 0);
  }
  
  EEPROM.commit();
  
  Serial.println("✓ EEPROM cleared successfully!");
  Serial.println("You can now re-upload your main sketch.");
}

void loop() {
  // Nothing to do
  delay(1000);
}

# GraphRAG Query Consistency Verification Report

This report evaluates the structural (Cypher syntax) and semantic consistency (Jaccard and Cosine similarity) of the GraphRAG query retrieval agent across 5 independent runs per question.

## Executive Summary

| Row ID | Question | Intent Consistency | Cypher Consistency | Syntactic Sim (Jaccard) | Semantic Sim (Cosine) | Avg Duration (s) | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | What is the target pin layout address and primary ... | 100.0% | 100.0% | 94.5% | 98.2% | 7.11s | 🟢 Highly Consistent |
| 2 | What is the message name, bit length, and byte ord... | 100.0% | 100.0% | 80.1% | 94.0% | 8.29s | 🟢 Highly Consistent |
| 3 | According to Section 1 of the Software SOW PDF, wh... | 100.0% | 100.0% | 84.5% | 99.0% | 2.16s | 🟢 Highly Consistent |
| 4 | Look up Asset ID HW-NODE-005 in the asset register... | 100.0% | 100.0% | 72.2% | 90.4% | 9.31s | 🟢 Highly Consistent |
| 5 | According to the Diagnostic Cluster Map table in t... | 100.0% | 100.0% | 86.7% | 89.6% | 5.82s | 🟢 Highly Consistent |
| 6 | If the structural calibration curve for the Sensor... | 100.0% | 60.0% | 51.0% | 87.1% | 8.01s | 🟡 Moderately Consistent |
| 7 | Trace the total end-to-end engineering dependency ... | 100.0% | 80.0% | 57.1% | 91.9% | 13.96s | 🟢 Highly Consistent |

## Overall Metrics
- **Overall Cypher Generation Stability**: **91.4%**
- **Overall Syntactic Response Consistency (Jaccard)**: **75.2%**
- **Overall Semantic Response Consistency (Cosine Embedding)**: **92.9%**

## Detailed Query Breakdowns

### Row 1: What is the target pin layout address and primary vendor sourcing for Asset ID HW-NODE-012?

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Vocabulary Consistency (Jaccard):** `94.5%` | **Semantic Consistency (Cosine):** `98.2%`  
**Performance:** Avg Duration: `7.11s` (StdDev: `2.43s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 5/5):
    ```cypher
    MATCH (source:Entity)-[r]-(target:Entity) WHERE toLower(source.id) CONTAINS 'hw_node_012' RETURN source, r, target
    ```

#### Sample Response (Run 1):
> For Asset ID **HW-NODE-012**, the requested details are as follows:
> 
> | Asset ID | Target Pin Layout Address | Primary Vendor Sourcing |
> | :--- | :--- | :--- |
> | **HW-NODE-012** | MCU_PAD_G01_P02 | Nexus Sourced |

----------------------------------------

### Row 2: What is the message name, bit length, and byte order configuration for CAN message ID 0x100?

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Vocabulary Consistency (Jaccard):** `80.1%` | **Semantic Consistency (Cosine):** `94.0%`  
**Performance:** Avg Duration: `8.29s` (StdDev: `3.67s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 1/5):
    ```cypher
    MATCH (source:Entity)-[r]-(target:Entity)
WHERE toLower(source.id) CONTAINS '0x100'
RETURN source, r, target
    ```

*   **Cypher Variation 2** (Frequency: 4/5):
    ```cypher
    MATCH (source:Entity)-[r]-(target:Entity) WHERE toLower(source.id) CONTAINS '0x100' RETURN source, r, target
    ```

#### Sample Response (Run 1):
> For CAN message ID **0x100**, the configuration details are as follows:
> 
> *   **Message Name:** `ECU_ETC_Pedal_Command`
> *   **Byte Order:** Intel
> 
> The message contains multiple signals with the following bit lengths:
> 
> | Signal Name | Bit Length |
> | :--- | :--- |
> | `ETC_AccelPedal_Pos_Valid` | 2 |
> | `ETC_AccelPedal_Track1_Raw` | 12 |
> | `ETC_AccelPedal_Track2_Raw` | 12 |
> | `ETC_Driver_Demand_Torque` | 16 |

----------------------------------------

### Row 3: According to Section 1 of the Software SOW PDF, what is the hard execution frame boundary for the sensor diagnostic loop?

**Intent Classifications:** `['VECTOR', 'VECTOR', 'VECTOR', 'VECTOR', 'VECTOR']`  
**Vocabulary Consistency (Jaccard):** `84.5%` | **Semantic Consistency (Cosine):** `99.0%`  
**Performance:** Avg Duration: `2.16s` (StdDev: `0.40s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 5/5):
    ```cypher
    Vector routing selected / Empty Cypher
    ```

#### Sample Response (Run 1):
> According to Section 1 (Distributed Signal Processing Boundaries) of the **Nexus ETC Software SOW 2026** (ID: `nexus_etc_software_sow_2026`), the hard execution frame boundary for diagnostic assertions looping through the target signal arrays is **under 2.5ms**.

----------------------------------------

### Row 4: Look up Asset ID HW-NODE-005 in the asset register. Find its cross-sheet calibration target row, navigate there, and tell me the minimum and maximum threshold limits for that parameter.

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Vocabulary Consistency (Jaccard):** `72.2%` | **Semantic Consistency (Cosine):** `90.4%`  
**Performance:** Avg Duration: `9.31s` (StdDev: `5.63s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 5/5):
    ```cypher
    MATCH (source:Entity)-[r]-(target:Entity) WHERE toLower(source.id) CONTAINS 'hw_node_005' RETURN source, r, target
    ```

#### Sample Response (Run 1):
> Based on the asset register and calibration database, the details for Asset ID **HW-NODE-005** are as follows:
> 
> *   **Asset ID:** HW-NODE-005
> *   **Cross-Sheet Calibration Target Row:** Look up `Calibration_Database` (Row 9)
> *   **Calibration Parameter:** `Sensor_Channel_5_Gain_Coefficient` (ID: CAL-PAR-005)
> 
> **Threshold Limits:**
> | Limit Type | Value |
> | :--- | :--- |
> | **Minimum Threshold** | 105 |
> | **Maximum Threshold** | 3995 |

----------------------------------------

### Row 5: According to the Diagnostic Cluster Map table in the Software SOW PDF, what communication sheet does DTC ID P2001 target, and what is its specific hex address map pin?

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Vocabulary Consistency (Jaccard):** `86.7%` | **Semantic Consistency (Cosine):** `89.6%`  
**Performance:** Avg Duration: `5.82s` (StdDev: `1.72s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 5/5):
    ```cypher
    MATCH (source:Entity)-[r]-(target:Entity) WHERE toLower(source.id) CONTAINS 'p2001' RETURN source, r, target
    ```

#### Sample Response (Run 1):
> Based on the Diagnostic Cluster Map in the Software SOW PDF (`Nexus_ETC_Software_SOW_2026.pdf`), the details for DTC ID **P2001** are as follows:
> 
> *   **Communication Sheet:** LIN Matrix
> *   **Hex Address Map Pin:** 0x00 (Bit 1)

----------------------------------------

### Row 6: If the structural calibration curve for the Sensor_Channel_0_Gain_Coefficient parameter undergoes severe adjustments, which software diagnostic error codes (DTC IDs) and physical microchip pin locations are directly affected?

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Vocabulary Consistency (Jaccard):** `51.0%` | **Semantic Consistency (Cosine):** `87.1%`  
**Performance:** Avg Duration: `8.01s` (StdDev: `2.86s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 1/5):
    ```cypher
    MATCH (source:Entity)-[r]-(target:Entity)
WHERE toLower(source.id) CONTAINS 'sensor_channel_0_gain_coefficient' OR toLower(source.display_name) CONTAINS 'sensor_channel_0_gain_coefficient'
RETURN source, r, target
    ```

*   **Cypher Variation 2** (Frequency: 3/5):
    ```cypher
    MATCH (source:Entity)-[r]-(target:Entity) WHERE toLower(source.id) CONTAINS 'sensor_channel_0_gain_coefficient' RETURN source, r, target
    ```

*   **Cypher Variation 3** (Frequency: 1/5):
    ```cypher
    MATCH (source:Entity)-[r]-(target:Entity)
WHERE toLower(source.id) CONTAINS 'sensor_channel_0_gain_coefficient' 
   OR toLower(source.display_name) CONTAINS 'sensor_channel_0_gain_coefficient'
RETURN source, r, target
    ```

#### Sample Response (Run 1):
> Based on the provided documentation, severe adjustments to the **Sensor_Channel_0_Gain_Coefficient** (ID: `cal_par_000`) affect the following diagnostic error codes and physical pin locations:
> 
> ### Affected Software Diagnostic Error Codes (DTCs)
> The `Sensor_Channel_0_Gain_Coefficient` is mapped to the signal `LIN_SIG_SensorChannel_0_Raw`. According to the Calibration Database and the **Nexus ETC Software SOW 2026** (Section 2: Comprehensive Diagnostic Cluster Map), these "Sensor Channel Data Inconsistency Loop" faults are triggered based on the target communications matrix. 
> 
> Since this parameter is linked to the **LIN_Matrix**, the following DTC IDs are directly affected:
> 
> | DTC ID | Diagnostic Description | Target Communication Sheet | Map Pin (Hex Address/Bit) |
> | :--- | :--- | :--- | :--- |
> | **P2001** | Sensor Channel Data Inconsistency Loop (Fault Check 1) | LIN_Matrix | 0x00 (Bit 1) |
> | **P2003** | Sensor Channel Data Inconsistency Loop (Fault Check 3) | LIN_Matrix | 0x00 (Bit 3) |
> | **P2005** | Sensor Channel Data Inconsistency Loop (Fault Check 5) | LIN_Matrix | 0x00 (Bit 5) |
> | **P2007** | Sensor Channel Data Inconsistency Loop (Fault Check 7) | LIN_Matrix | 0x00 (Bit 7) |
> | **P2009** | Sensor Channel Data Inconsistency Loop (Fault Check 9) | LIN_Matrix | 0x01 (Bit 1) |
> | **P2011** | Sensor Channel Data Inconsistency Loop (Fault Check 11) | LIN_Matrix | 0x01 (Bit 3) |
> 
> ### Affected Physical Microchip Pin Locations
> The physical mapping is governed by the hexadecimal addresses and bits specified in the SOW Diagnostic Cluster Map for the **LIN_Matrix**:
> 
> *   **0x00 (Bits 1, 3, 5, 7)**
> *   **0x01 (Bits 1, 3)**

----------------------------------------

### Row 7: Trace the total end-to-end engineering dependency chain for the Accelerator Pedal signal: Identify its raw signal name in the CAN communication matrix, find which calibration parameter key binds to it, and state what severe mitigation action the software must execute if it experiences a loop failure.

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Vocabulary Consistency (Jaccard):** `57.1%` | **Semantic Consistency (Cosine):** `91.9%`  
**Performance:** Avg Duration: `13.96s` (StdDev: `11.79s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 1/5):
    ```cypher
    MATCH path = (source:Entity)-[r*..4]-(target:Entity) 
WHERE toLower(source.id) CONTAINS 'accelerator_pedal_signal' 
RETURN path
    ```

*   **Cypher Variation 2** (Frequency: 2/5):
    ```cypher
    MATCH path = (source:Entity)-[r*..4]-(target:Entity) WHERE toLower(source.id) CONTAINS 'accelerator_pedal_signal' RETURN path
    ```

*   **Cypher Variation 3** (Frequency: 1/5):
    ```cypher
    MATCH path = (sig:Entity)-[r*..4]-(target:Entity) WHERE toLower(sig.id) CONTAINS 'accelerator_pedal_signal' RETURN path
    ```

*   **Cypher Variation 4** (Frequency: 1/5):
    ```cypher
    MATCH path = (source:Entity)-[r*..4]-(target:Entity)
WHERE toLower(source.id) CONTAINS 'accelerator_pedal_signal'
RETURN path
    ```

#### Sample Response (Run 1):
> Based on the provided engineering documentation, the end-to-end dependency chain for the Accelerator Pedal signal is as follows:
> 
> *   **Raw Signal Name (CAN Communication Matrix):**
>     The raw signals associated with the accelerator pedal are **`ETC_AccelPedal_Track1_Raw`** and **`ETC_AccelPedal_Track2_Raw`** (both found in Msg ID `0x100`, Message Name `ECU_ETC_Pedal_Command`).
> 
> *   **Calibration Parameter Binding:**
>     According to the **Asset Register**, the signal bindings are mapped via the **Calibration_Database**. Specifically, for the hardware nodes processing these signals (e.g., Transducer Calibration Nodes), the bindings are found in the **Calibration_Database (Row 5, 7, 9, 11, 13, 15)**.
> 
> *   **Severe Mitigation Action (Loop Failure):**
>     For a "Sensor Channel Data Inconsistency Loop" (which corresponds to diagnostic loop failures), the software must execute the following mitigation based on the specific DTC triggered:
>     *   **Action:** **Initiate System Safe Mode** (Tiers 0-3 depending on the specific fault check) and **cut voltage rails instantly**. 
>     *(Reference: Nexus ETC Software SOW 2026, Section 2: Comprehensive Diagnostic Cluster Map)*

----------------------------------------

# GraphRAG Query Consistency Verification Report

This report evaluates the structural and semantic consistency of the GraphRAG query retrieval agent across 5 independent runs per question.

## Executive Summary

| Row ID | Question | Intent Consistency | Cypher Consistency | Avg Similarity | Avg Duration (s) | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | What is the target pin layout address and primary ... | 100.0% | 100.0% | 90.0% | 7.68s | 🟢 Highly Consistent |
| 2 | What is the message name, bit length, and byte ord... | 100.0% | 80.0% | 86.5% | 10.66s | 🟢 Highly Consistent |
| 3 | According to Section 1 of the Software SOW PDF, wh... | 100.0% | 100.0% | 84.0% | 2.70s | 🟢 Highly Consistent |
| 4 | Look up Asset ID HW-NODE-005 in the asset register... | 100.0% | 60.0% | 82.2% | 7.34s | 🟡 Moderately Consistent |
| 5 | According to the Diagnostic Cluster Map table in t... | 100.0% | 100.0% | 100.0% | 14.85s | 🟢 Highly Consistent |
| 6 | If the structural calibration curve for the Sensor... | 100.0% | 40.0% | 56.3% | 18.56s | 🔴 Inconsistent |
| 7 | Trace the total end-to-end engineering dependency ... | 100.0% | 100.0% | 64.2% | 16.46s | 🟡 Moderately Consistent |

## Overall Metrics
- **Overall Cypher Generation Stability**: **82.9%**
- **Overall Semantic Response Consistency (Jaccard word-overlap)**: **80.5%**

## Detailed Query Breakdowns

### Row 1: What is the target pin layout address and primary vendor sourcing for Asset ID HW-NODE-012?

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Performance:** Avg Duration: `7.68s` (StdDev: `6.41s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 5/5):
    ```cypher
    MATCH (hw:Entity)-[r]-(target:Entity) WHERE toLower(hw.id) CONTAINS 'hw_node_012' RETURN hw, r, target
    ```

#### Sample Response (Run 1):
> For Asset ID **HW-NODE-012** (Electronic Sub-Module Category 12), the details are as follows:
> 
> *   **Target Pin Layout Address:** `MCU_PAD_G01_P02`
> *   **Primary Vendor Sourcing:** Nexus Sourced

----------------------------------------

### Row 2: What is the message name, bit length, and byte order configuration for CAN message ID 0x100?

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Performance:** Avg Duration: `10.66s` (StdDev: `8.74s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 1/5):
    ```cypher
    MATCH (m:Entity)-[r]-(target:Entity) WHERE toLower(m.id) CONTAINS '0x100' OR toLower(m.display_name) CONTAINS '0x100' RETURN m, r, target
    ```

*   **Cypher Variation 2** (Frequency: 4/5):
    ```cypher
    MATCH (m:Entity)-[r]-(target:Entity) WHERE toLower(m.id) CONTAINS '0x100' RETURN m, r, target
    ```

#### Sample Response (Run 1):
> Based on the provided CAN Matrix data, the configuration for CAN message ID **0x100** is as follows:
> 
> *   **Message Name:** `ECU_ETC_Pedal_Command`
> *   **Byte Order:** Intel
> 
> Because this message contains multiple signals, the **bit length** varies by signal:
> 
> | Signal Name | Bit Length |
> | :--- | :--- |
> | `ETC_AccelPedal_Pos_Valid` | 2 bits |
> | `ETC_AccelPedal_Track1_Raw` | 12 bits |
> | `ETC_AccelPedal_Track2_Raw` | 12 bits |
> | `ETC_Driver_Demand_Torque` | 16 bits |

----------------------------------------

### Row 3: According to Section 1 of the Software SOW PDF, what is the hard execution frame boundary for the sensor diagnostic loop?

**Intent Classifications:** `['VECTOR', 'VECTOR', 'VECTOR', 'VECTOR', 'VECTOR']`  
**Performance:** Avg Duration: `2.70s` (StdDev: `0.86s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 5/5):
    ```cypher
    Vector routing selected / Empty Cypher
    ```

#### Sample Response (Run 1):
> Based on Section 1 of the **Nexus ETC Software SOW 2026** (ID: `nexus_etc_software_sow_2026`), the hard execution frame boundary for the diagnostic assertions is that they must loop through the target signal arrays in **under 2.5ms**.

----------------------------------------

### Row 4: Look up Asset ID HW-NODE-005 in the asset register. Find its cross-sheet calibration target row, navigate there, and tell me the minimum and maximum threshold limits for that parameter.

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Performance:** Avg Duration: `7.34s` (StdDev: `3.88s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 3/5):
    ```cypher
    MATCH (hw:Entity)-[r]-(target:Entity) WHERE toLower(hw.id) CONTAINS 'hw_node_005' RETURN hw, r, target
    ```

*   **Cypher Variation 2** (Frequency: 1/5):
    ```cypher
    MATCH (n:Entity)-[r]-(target:Entity) WHERE toLower(n.id) CONTAINS 'hw_node_005' RETURN n, r, target
    ```

*   **Cypher Variation 3** (Frequency: 1/5):
    ```cypher
    MATCH (hw:Entity)-[r:CALIBRATES]-(cal:Entity) WHERE toLower(hw.id) CONTAINS 'hw_node_005' RETURN hw, r, cal
    ```

#### Sample Response (Run 1):
> Based on the provided asset register and calibration database, here are the details for Asset ID **HW-NODE-005**:
> 
> *   **Asset ID:** HW-NODE-005
> *   **Functional Component:** Transducer Calibration Node 5
> *   **Cross-Sheet Calibration Target:** Calibration_Database (Row 9)
> *   **Calibration Parameter:** `Sensor_Channel_5_Gain_Coefficient` (ID: **CAL-PAR-005**)
> 
> **Threshold Limits:**
> *   **Minimum Threshold:** 105
> *   **Maximum Threshold:** 3995

----------------------------------------

### Row 5: According to the Diagnostic Cluster Map table in the Software SOW PDF, what communication sheet does DTC ID P2001 target, and what is its specific hex address map pin?

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Performance:** Avg Duration: `14.85s` (StdDev: `9.47s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 5/5):
    ```cypher
    MATCH (dtc:Entity)-[r]-(target:Entity) WHERE toLower(dtc.id) CONTAINS 'p2001' RETURN dtc, r, target
    ```

#### Sample Response (Run 1):
> Based on the Diagnostic Cluster Map provided in the **Nexus_ETC_Software_SOW_2026.pdf**, the details for DTC ID **P2001** are as follows:
> 
> *   **Communication Sheet Target:** LIN Matrix
> *   **Specific Hex Address Map Pin:** 0x00 (Bit 1)

----------------------------------------

### Row 6: If the structural calibration curve for the Sensor_Channel_0_Gain_Coefficient parameter undergoes severe adjustments, which software diagnostic error codes (DTC IDs) and physical microchip pin locations are directly affected?

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Performance:** Avg Duration: `18.56s` (StdDev: `8.85s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 1/5):
    ```cypher
    MATCH (c:Entity)-[r]-(target:Entity) 
WHERE toLower(c.id) CONTAINS 'sensor_channel_0_gain_coefficient' 
RETURN c, r, target
    ```

*   **Cypher Variation 2** (Frequency: 1/5):
    ```cypher
    MATCH (cal:Entity)-[r]-(target:Entity) 
WHERE toLower(cal.id) CONTAINS 'sensor_channel_0_gain_coefficient' 
OR toLower(cal.display_name) CONTAINS 'sensor_channel_0_gain_coefficient'
RETURN cal, r, target
    ```

*   **Cypher Variation 3** (Frequency: 1/5):
    ```cypher
    MATCH (cal:Entity)-[r]-(affected:Entity) WHERE toLower(cal.id) CONTAINS 'sensor_channel_0_gain_coefficient' RETURN cal, r, affected
    ```

*   **Cypher Variation 4** (Frequency: 1/5):
    ```cypher
    MATCH (cal:Entity)-[r]-(target:Entity) WHERE toLower(cal.id) CONTAINS 'sensor_channel_0_gain_coefficient' OR toLower(cal.display_name) CONTAINS 'sensor_channel_0_gain_coefficient' RETURN cal, r, target
    ```

*   **Cypher Variation 5** (Frequency: 1/5):
    ```cypher
    MATCH (cal:Entity)-[r]-(affected:Entity) 
WHERE toLower(cal.id) CONTAINS 'sensor_channel_0_gain_coefficient' 
RETURN cal, r, affected
    ```

#### Sample Response (Run 1):
> Based on the provided structural graph relationships and semantic text segments, the impact of severe adjustments to the **Sensor_Channel_0_Gain_Coefficient** is as follows:
> 
> ### 1. Affected Physical Microchip Pin Location
> The calibration parameter `Sensor_Channel_0_Gain_Coefficient` (ID: `cal_par_000`) is linked via a **CALIBRATES** relationship to the hardware node **Electronic Sub-Module Category 0** (ID: `hw_node_000`). 
> *   **Physical Pin Location:** `MCU_PAD_G00_P00` (as specified in the Asset_Register row for HW-NODE-000).
> 
> ### 2. Affected Software Diagnostic Error Codes (DTC IDs)
> The calibration parameter `cal_par_000` binds to the signal **LIN_SIG_SensorChannel_0_Raw** (ID: `lin_sig_sensorchannel_0_raw`). The `Calibration_Database` explicitly states that this parameter triggers a "Diagnostic Trouble Code: See SOW Section 3 Matrix."
> 
> According to the **Nexus ETC Software SOW 2026** (Section 2: Comprehensive Diagnostic Cluster Map), the "Sensor Channel Data Inconsistency Loop" diagnostics are mapped to the **LIN_Matrix**. The specific DTCs associated with the LIN_Matrix are:
> 
> | DTC ID | Diagnostic Description | Target Communications Sheet | Hex Address |
> | :--- | :--- | :--- | :--- |
> | **P2001** | Sensor Channel Data Inconsistency Loop (Check 1) | LIN_Matrix | 0x00 (Bit 1) |
> | **P2003** | Sensor Channel Data Inconsistency Loop (Check 3) | LIN_Matrix | 0x00 (Bit 3) |
> | **P2005** | Sensor Channel Data Inconsistency Loop (Check 5) | LIN_Matrix | 0x00 (Bit 5) |
> | **P2007** | Sensor Channel Data Inconsistency Loop (Check 7) | LIN_Matrix | 0x00 (Bit 7) |
> | **P2009** | Sensor Channel Data Inconsistency Loop (Check 9) | LIN_Matrix | 0x01 (Bit 1) |
> | **P2011** | Sensor Channel Data Inconsistency Loop (Check 11) | LIN_Matrix | 0x01 (Bit 3) |
> 
> **Summary of Impact:**
> *   **Hardware:** `MCU_PAD_G00_P00`
> *   **Software Diagnostics:** DTCs **P2001, P2003, P2005, P2007, P2009, and P2011** (all LIN_Matrix based "Sensor Channel Data Inconsistency Loop" faults).

----------------------------------------

### Row 7: Trace the total end-to-end engineering dependency chain for the Accelerator Pedal signal: Identify its raw signal name in the CAN communication matrix, find which calibration parameter key binds to it, and state what severe mitigation action the software must execute if it experiences a loop failure.

**Intent Classifications:** `['CYPHER', 'CYPHER', 'CYPHER', 'CYPHER', 'CYPHER']`  
**Performance:** Avg Duration: `16.46s` (StdDev: `7.86s`)

#### Generated Cypher Syntax Breakdown:

*   **Cypher Variation 1** (Frequency: 3/5):
    ```cypher
    MATCH path = (sig:Entity)-[r*..4]-(target:Entity) 
WHERE toLower(sig.id) CONTAINS 'accelerator_pedal_signal' 
RETURN path
    ```

*   **Cypher Variation 2** (Frequency: 2/5):
    ```cypher
    MATCH path = (sig:Entity)-[r*..4]-(target:Entity) WHERE toLower(sig.id) CONTAINS 'accelerator_pedal_signal' RETURN path
    ```

#### Sample Response (Run 1):
> Based on the provided engineering documentation, the end-to-end dependency chain for the Accelerator Pedal signal is traced as follows:
> 
> ### 1. Raw Signal Identification (CAN Communication Matrix)
> In the **CAN Matrix** (`can_matrix`), the Accelerator Pedal is represented by two raw signal tracks within the `ECU_ETC_Pedal_Command` message (Msg ID: `0x100`):
> *   **ETC_AccelPedal_Track1_Raw**
> *   **ETC_AccelPedal_Track2_Raw**
> 
> ### 2. Calibration Parameter Binding
> According to the **Asset Register** (`asset_register`), signal bindings must align with the Asset_Register nodes and their corresponding cross-sheet references. 
> *   The Accelerator Pedal signals are processed via hardware nodes. For example, **HW-NODE-001** (Transducer Calibration Node 1) and **HW-NODE-003** (Transducer Calibration Node 3) are designated as calibration nodes.
> *   The binding for these nodes is mapped to the **Calibration_Database**, specifically:
>     *   HW-NODE-001 $\rightarrow$ **Calibration_Database (Row 5)**
>     *   HW-NODE-003 $\rightarrow$ **Calibration_Database (Row 7)**
> 
> ### 3. Severe Mitigation Action (Loop Failure)
> If the software experiences a "Sensor Channel Data Inconsistency Loop" (a loop failure), the mitigation action is determined by the DTC ID mapping in the **Nexus ETC Software SOW 2026** (`nexus_etc_software_sow_2026`). 
> 
> Depending on which verification fault check (0-12) triggers the loop failure, the software must execute the following severe mitigation:
> *   **Action:** **"Initiate System Safe Mode"** (Tier 0, 1, 2, or 3 depending on the specific DTC) **"and cut voltage rails instantly."**
> 
> **Summary Table: Dependency Trace**
> 
> | Component | Detail | Reference ID |
> | :--- | :--- | :--- |
> | **Raw CAN Signal** | `ETC_AccelPedal_Track1_Raw` / `ETC_AccelPedal_Track2_Raw` | `can_matrix` |
> | **Calibration Key** | `Calibration_Database` (Rows 5 & 7) | `asset_register` |
> | **Mitigation Action** | Initiate System Safe Mode and cut voltage rails instantly | `nexus_etc_software_sow_2026` |

----------------------------------------

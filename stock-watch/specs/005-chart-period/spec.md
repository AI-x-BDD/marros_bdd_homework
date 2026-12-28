# Feature Specification: 日 K、週 K、月 K

**Feature Branch**: `005-chart-period`（只是名稱，尚未建立分支）

**Created**: 2026-12-22

**Status**: Draft

**Input**: User description: "請讀「原始材料」資料夾裡的原話和截圖，寫出看盤網站的規格"

先看「[共用規格](../共用規格.md)」。本階段約束、怎麼讀，和每一份都要符合的需求，都寫在那裡。

## User Scenarios & Testing（使用者情境與測試） *(mandatory)*

### User Story 1 - 切換日 K、週 K、月 K (Priority: P2)

使用者切換 K 線的週期。均線、成交量和所有副圖都跟著新週期重新計算。

**Why this priority**: 這是使用者 12 月 22 日明確追加的需求。它建立在「[日 K 線圖](../002-daily-chart/spec.md)」和「[技術指標](../003-indicators/spec.md)」之上。

**Independent Test**: 用同一檔證券切換三種週期。核對 K 棒的開高低收量，以及指標是否改用新週期的 K 棒計算。

**Acceptance Scenarios**:

1. **Given** 使用者正在看一檔證券的日 K 線圖
   - **When** 他選週 K
   - **Then** 每根 K 棒代表一週，均線、成交量和所有副圖都用週 K 重新計算

<br>

2. **Given** 使用者正在看一檔證券的日 K 線圖，KD 的天數設定是 9
   - **When** 他切換到月 K
   - **Then** KD 用最近 9 根月 K 計算

<br>

3. **Given** 本週還沒結束
   - **When** 使用者看一檔證券的週 K 線圖
   - **Then** 最後一根 K 棒用本週已經有的交易日算出

<br>

4. **Given** 使用者正在看台積電的週 K 線圖
   - **When** 他換看鴻海
   - **Then** 看到的是鴻海的週 K 線圖

**Functional Requirements（功能需求）**:

- **FR-001**: 使用者必須能切換日 K、週 K 和月 K。預設是日 K。切換的按鈕放在 K 線圖的左上方，用「分段按鈕」（segmented control）：一排緊緊相連的按鈕，一次只能選一個，選到的那一個有底色，參考截圖。不可以做成分頁標籤（tab）的樣子。
  1. 換看另一檔證券或加權指數時，週期不變。例如正在看週 K，換一檔以後還是週 K。

<br>

- **FR-002**: 週 K 和月 K 的開盤是期間內第一個交易日的開盤，收盤是最後一個交易日的收盤，最高和最低取期間內的極值，成交量取合計。還沒結束的週或月，用已經有的交易日計算。（補充）
  1. 一週或一個月都沒有成交時，那一週或那一個月沒有 K 棒。
  2. 一週跨過兩個月或兩個年度時，仍然算同一根週 K。

<br>

- **FR-003**: 切換週期時，均線、成交量和所有副圖的指標都必須改用新週期的 K 棒重新計算。

也要符合的共用需求：[共用 FR-002](../共用規格.md)、[共用 FR-004](../共用規格.md)。

**Non-Functional Requirements（非功能性需求）**:

- **NFR-001**（效能）: 使用者切換週期後，95% 的情況下必須在 1 秒內看到更新後的圖。（補充）

## Success Criteria（成功標準） *(mandatory)*

也要符合「[共用規格](../共用規格.md#success-criteria成功標準-mandatory)」的成功標準。

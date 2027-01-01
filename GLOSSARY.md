# Railway operation

These terms describe how an operator follows a train across a layout.

## Language

**World**:
A self-contained railway with one **layout**, its own **train roster** and all associated settings and **train assignments**.

**Train**:
A locomotive or group of vehicles operated as one unit. Its identity belongs to one **world** and can persist when its locomotive changes.

**Train roster**:
The collection of **trains** registered in one **world**, together with their properties.

**Layout**:
A model railway defined by its **track sections** and the connections between them.

**Active world**:
The **world** currently selected for operation.

**Track section**:
A defined stretch of track whose occupancy can be considered separately from adjacent stretches.

**Adjacent sections**:
Two **track sections** a **train** can move between directly without crossing another section.

**Consecutive sections**:
A sequence of **track sections** along a path with no intervening section skipped.

**Open line**:
An unbranched path of **consecutive sections** with two distinct ends.

**Closed loop**:
An unbranched circuit of **track sections** that a **train** can traverse repeatedly without reversing.

**Occupancy**:
The presence of any part of a **train** in a **track section**. A section can be known to be occupied even when the train's identity is unknown.

**Occupancy feedback**:
A detector's report of whether it senses a vehicle in a **track section**. The report can differ from actual **occupancy** if a vehicle goes undetected.

**Occupancy state**:
What is currently known about a **track section** from **occupancy feedback**. The state is *free* when no vehicle is detected, *occupied* when a vehicle is detected and *unknown* when reliable feedback is unavailable.

**Continuous occupancy detection**:
A form of **occupancy feedback** that stays active while a detectable vehicle is present in a **track section**, even when stationary.

**S88 input**:
A numbered connection on a feedback module that receives the detector signal for a **track section**.

**S88 address**:
The position of a feedback module in the chain paired with the number of an **S88 input** on that module. For example, 2:1 means input 1 on the second module.

**Train location**:
The set of **track sections** occupied by a particular **train**, including any sections still occupied by its rear.

**Train assignment**:
The operator's confirmation of which **train** occupies a given **train location** within a **world**.

**Train length**:
The physical length of a coupled **train** from end to end.

**Section length**:
The physical distance along the track between the two boundaries of a **track section**.

# Science Olympiad EV - Documentation Index

## 📚 Complete Documentation Guide

This index helps you find the right documentation for your needs.

---

## 🚀 Getting Started (Read These First)

### 1. [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md)
**Read this FIRST!**
- What has been created
- System architecture
- Key algorithms explained
- Next steps guide
- Quick start summary

**Time to read:** 15-20 minutes  
**When to use:** Before doing anything else

---

### 2. [README.md](README.md)
**High-level project overview**
- Feature list
- Hardware/software requirements
- Quick start guide
- How it works
- Competition tips

**Time to read:** 10 minutes  
**When to use:** After SYSTEM_OVERVIEW, before uploading code

---

## 🔧 Configuration & Calibration

### 3. [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)
**Complete parameter reference**
- Every parameter explained in detail
- Calibration procedures
- Testing procedures
- Troubleshooting guide
- Example configurations
- Competition strategy

**Time to read:** 30-40 minutes (reference document)  
**When to use:** During calibration, when tuning, troubleshooting

---

### 4. [CALIBRATION_WORKSHEET.md](CALIBRATION_WORKSHEET.md)
**Printable testing worksheet**
- Vehicle measurements
- Test result tables
- Settings tracking
- Competition checklist

**Time to read:** 5 minutes  
**When to use:** Print and use during ALL testing sessions

---

## 🎯 Bonus Challenge System

### 5. [BONUS_CHALLENGE_EXPLAINED.md](BONUS_CHALLENGE_EXPLAINED.md)
**Deep dive into bonus challenge**
- Correct track layout diagrams
- Lateral offset calculation
- Gap width strategies
- Testing progression
- Competition day workflow

**Time to read:** 20-25 minutes  
**When to use:** When attempting bonus challenge

---

## 📋 Competition Day

### 6. [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
**Competition day cheat sheet**
- Pre-run checklist
- Common adjustments
- LED indicators
- Quick troubleshooting

**Time to read:** 3 minutes  
**When to use:** At competition, between runs

---

## 📁 Code Files

### 7. `rotev/rotev.ino`
**Main control code**
- Configuration parameters (lines 1-50)
- State variables (lines 51-100)
- Helper functions (lines 101-200)
- Setup function (lines 201-250)
- Main control loop (lines 251-425)

**When to modify:** Every run (target distance/time), during calibration

---

## 🗺️ Reading Path by Experience Level

### Beginner (Never used Arduino or robotics)

**Day 1:**
1. Read [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) - Understand what you have
2. Read [README.md](README.md) - Learn the basics

**Day 2-3:**
3. Install Arduino IDE and library
4. Read [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Sections: "Quick Start" and "Vehicle Calibration"
5. Upload code with default settings
6. Test basic functionality

**Week 1:**
7. Print [CALIBRATION_WORKSHEET.md](CALIBRATION_WORKSHEET.md)
8. Follow "Straight Line Calibration" in [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)
9. Document all tests

**Week 2:**
10. Master straight lines
11. Read [BONUS_CHALLENGE_EXPLAINED.md](BONUS_CHALLENGE_EXPLAINED.md) if attempting bonus

**Competition Day:**
12. Use [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

---

### Intermediate (Some Arduino/robotics experience)

**Day 1:**
1. Skim [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md)
2. Read [README.md](README.md)
3. Read [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Focus on parameters
4. Upload code and test

**Week 1:**
5. Print [CALIBRATION_WORKSHEET.md](CALIBRATION_WORKSHEET.md)
6. Calibrate straight lines
7. Test multiple distances/times

**Week 2:**
8. Read [BONUS_CHALLENGE_EXPLAINED.md](BONUS_CHALLENGE_EXPLAINED.md)
9. Test bonus challenge
10. Fine-tune parameters

**Competition:**
11. Use [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

---

### Advanced (Experienced with control systems)

**Day 1:**
1. Read [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) - Focus on algorithms
2. Skim [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)
3. Review code in `rotev/rotev.ino`
4. Upload and test

**Week 1:**
5. Calibrate and tune
6. Optimize PID parameters
7. Test bonus challenge
8. Test lateral offsets

**Competition:**
9. Use [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

---

## 🎯 Reading Path by Goal

### Goal: "I just want to get it working"

1. [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) - Quick Start Summary section
2. [README.md](README.md) - Quick Start section
3. Upload code with defaults
4. Test and adjust TRIM_BIAS and SPEED_CALIBRATION
5. Use [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for adjustments

---

### Goal: "I want to understand how it works"

1. [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) - Complete read
2. [README.md](README.md) - "How It Works" section
3. [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - "Advanced Tuning" section
4. Review code with understanding of algorithms

---

### Goal: "I want maximum accuracy for straight runs"

1. [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Complete read
2. [CALIBRATION_WORKSHEET.md](CALIBRATION_WORKSHEET.md) - Print and use
3. Follow calibration procedure exactly
4. Test extensively with different distances/times
5. Document optimal settings

---

### Goal: "I want to master the bonus challenge"

1. [README.md](README.md) - "Understanding the Track Layout" section
2. [BONUS_CHALLENGE_EXPLAINED.md](BONUS_CHALLENGE_EXPLAINED.md) - Complete read
3. [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - "Lateral Offset Testing" section
4. Follow testing progression in BONUS_CHALLENGE_EXPLAINED
5. Start with wide gap, gradually narrow

---

### Goal: "I need to troubleshoot a problem"

1. [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Quick troubleshooting section
2. [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - "Troubleshooting" section
3. [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) - "Troubleshooting Decision Tree"
4. Check code comments for specific issues

---

### Goal: "Competition is tomorrow!"

1. [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Read completely
2. [CALIBRATION_WORKSHEET.md](CALIBRATION_WORKSHEET.md) - Review your documented settings
3. Test on competition-like surface
4. Prepare 2-3 configurations (straight + bonus if confident)
5. Bring laptop, USB cable, printed QUICK_REFERENCE

---

## 📊 Document Comparison

| Document | Length | Depth | Use Case |
|----------|--------|-------|----------|
| SYSTEM_OVERVIEW | Long | Deep | Understanding system |
| README | Medium | Medium | Getting started |
| CONFIGURATION_GUIDE | Very Long | Very Deep | Reference & tuning |
| CALIBRATION_WORKSHEET | Medium | Practical | Testing & documentation |
| BONUS_CHALLENGE_EXPLAINED | Long | Deep | Bonus challenge |
| QUICK_REFERENCE | Short | Shallow | Competition day |

---

## 🔍 Finding Specific Information

### "How do I set the target distance?"
→ [QUICK_REFERENCE.md](QUICK_REFERENCE.md) or [README.md](README.md) - Quick Start

### "What does TRIM_BIAS do?"
→ [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Vehicle Calibration section

### "How does the waypoint system work?"
→ [BONUS_CURVE_EXPLAINED.md](BONUS_CURVE_EXPLAINED.md) - Waypoint System section

### "Vehicle curves left, what do I do?"
→ [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Common Adjustments

### "What are the PID parameters?"
→ [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Control Tuning section

### "How do I calculate lateral offset for bonus?"
→ [BONUS_CHALLENGE_EXPLAINED.md](BONUS_CHALLENGE_EXPLAINED.md) - Calculate Target Lateral Offset

### "What's the competition strategy?"
→ [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Competition Strategy section

### "How does odometry work?"
→ [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) - Key Algorithms section

---

## 📱 Printable Documents

**Print these for competition:**
1. [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Keep in your kit
2. [CALIBRATION_WORKSHEET.md](CALIBRATION_WORKSHEET.md) - Fill out during testing

**Optional prints:**
3. [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Parameter reference
4. [BONUS_CHALLENGE_EXPLAINED.md](BONUS_CHALLENGE_EXPLAINED.md) - If attempting bonus

---

## 💡 Pro Tips

### For Reading Efficiency
- Start with SYSTEM_OVERVIEW for big picture
- Use CONFIGURATION_GUIDE as reference (don't read cover-to-cover)
- Print QUICK_REFERENCE for competition day
- Keep CALIBRATION_WORKSHEET with your vehicle

### For Learning
- Read documents in order of your experience level
- Don't skip SYSTEM_OVERVIEW
- Actually print and use CALIBRATION_WORKSHEET
- Review code while reading algorithm explanations

### For Competition Success
- Master straight lines before attempting bonus
- Document everything in CALIBRATION_WORKSHEET
- Bring printed QUICK_REFERENCE to competition
- Review CONFIGURATION_GUIDE troubleshooting section

---

## 📞 Quick Help

### "I'm completely lost, where do I start?"
→ Read [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) from beginning to end

### "I need to upload code right now"
→ [README.md](README.md) - Quick Start (3 steps)

### "Competition is in 1 hour"
→ [QUICK_REFERENCE.md](QUICK_REFERENCE.md) + your CALIBRATION_WORKSHEET

### "Something's wrong but I don't know what"
→ [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Troubleshooting section

### "I want to understand the math"
→ [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) - Key Algorithms section

---

## 📈 Recommended Timeline

### 2 Weeks Before Competition
- Read SYSTEM_OVERVIEW and README
- Upload code and test
- Begin straight-line calibration
- Use CALIBRATION_WORKSHEET

### 1 Week Before Competition
- Master straight lines
- Test multiple distances/times
- Read BONUS_CURVE_EXPLAINED if attempting
- Begin bonus testing

### 3 Days Before Competition
- Final calibration on competition surface
- Prepare multiple configurations
- Print QUICK_REFERENCE
- Review CALIBRATION_WORKSHEET

### Competition Day
- Use QUICK_REFERENCE
- Trust your documented settings
- Stay calm and methodical

---

## ✅ Documentation Checklist

Before competition, make sure you've:
- [ ] Read SYSTEM_OVERVIEW
- [ ] Read README
- [ ] Reviewed relevant sections of CONFIGURATION_GUIDE
- [ ] Printed and filled out CALIBRATION_WORKSHEET
- [ ] Read BONUS_CURVE_EXPLAINED (if attempting bonus)
- [ ] Printed QUICK_REFERENCE for competition
- [ ] Documented your successful settings
- [ ] Tested on competition-like surface

---

## 🎓 Learning Resources

### Understanding Control Systems
- Read SYSTEM_OVERVIEW - Control Flow section
- Study PID algorithm explanation
- Review code comments in main loop

### Understanding Path Planning
- Read BONUS_CURVE_EXPLAINED completely
- Study waypoint generation code
- Experiment with custom waypoints

### Understanding Sensor Fusion
- Read SYSTEM_OVERVIEW - Sensor Fusion section
- Study odometry calculations in code
- Review correction layer explanations

---

## 📝 Summary

**Total Documentation:** 7 files  
**Total Pages:** ~50 pages if printed  
**Essential Reading Time:** 1-2 hours  
**Complete Reading Time:** 3-4 hours  

**Minimum to compete:**
1. SYSTEM_OVERVIEW (Quick Start section)
2. README (Quick Start section)
3. QUICK_REFERENCE (complete)

**Recommended for success:**
1. SYSTEM_OVERVIEW (complete)
2. README (complete)
3. CONFIGURATION_GUIDE (relevant sections)
4. CALIBRATION_WORKSHEET (printed and used)
5. QUICK_REFERENCE (printed)

**For bonus challenge, add:**
6. BONUS_CHALLENGE_EXPLAINED (complete)

---

**You have everything you need. Now go build, test, and compete! 🏆**

---

## Quick Links

- [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) - Start here
- [README.md](README.md) - Project overview
- [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Complete reference
- [CALIBRATION_WORKSHEET.md](CALIBRATION_WORKSHEET.md) - Testing worksheet
- [BONUS_CHALLENGE_EXPLAINED.md](BONUS_CHALLENGE_EXPLAINED.md) - Bonus challenge guide
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Competition cheat sheet
- `rotev.ino` - Main code file

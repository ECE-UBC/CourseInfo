---
course_code: CPEN331
syllabus_schema: 1
---

<!-- Edit the text and table rows. Keep the block markers in order. -->

<!-- syllabus:block b000 -->
01  /  COURSE OVERVIEW

<!-- syllabus:block b001 -->
# CPEN 331: Operating Systems (4 credits)

<!-- syllabus:block b002 -->
### Course description ([calendar entry](<https://vancouver.calendar.ubc.ca/course-descriptions/courses/cpenv-331-operating-systems>))

<!-- syllabus:block b003 -->
Operating systems, their design and their implementation. Process concurrency, synchronization, communication and scheduling. Device drivers, memory management, virtual memory, file systems, networking and security.

<!-- syllabus:block b004 -->
| **Prerequisites** | CPEN 212 and CPEN 221 |
| --- | --- |
| **Corequisites** | None |

<!-- syllabus:block b005 -->
### Teaching team and communication

<!-- syllabus:block b006 -->
| **Course contact** | Alexandra Fedorova |
| --- | --- |
| **Email** | [sasha@ece.ubc.ca](<mailto:sasha@ece.ubc.ca>) |
| **Office hours** | \[instructor office hours\] |
| **Teaching assistants** | \[names, roles, contact details and office hours\] |
| **Course site** | \[Canvas or website link\] |
| **Discussion forum** | \[link and intended use\] |
| **Communication** | \[where announcements appear, how to ask questions, and expected response time\] |

<!-- syllabus:block b007 -->
### Meetings and contact hours

<!-- syllabus:block b008 -->
| **Activity** | **Schedule and location** | **Hours per week** |
| --- | --- | --- |
| Lectures | \[Schedule and location\] | 3 |
| Laboratories / tutorials / studios | \[Activity allocation and location\] | 3 |

<!-- syllabus:block b010 -->
Course format: \[Delivery mode and participation expectations\]. All stated times use \[Time zone\].

<!-- syllabus:block b011 -->
### Place of learning

<!-- syllabus:block b012 -->
Our course meets on UBC’s Point Grey campus, on the traditional, ancestral, and unceded territory of the xʷməθkʷəy̓əm (Musqueam) people.

<!-- syllabus:block b013 -->
02  /  LEARNING OUTCOMES

<!-- syllabus:block b014 -->
## Learning outcomes, graduate attributes, academic units

<!-- syllabus:block b015 -->
| **Outcome** | **What you will be able to do** |
| --- | --- |
| **LO1** | Explain how operating systems virtualize resources. |
| **LO2** | Explain how operating systems provide protection. |
| **LO3** | Explain concurrency in operating systems. |
| **LO4** | Navigate the source code of OS/161, a BSD-like teaching operating system. |
| **LO5** | Implement synchronization primitives. |
| **LO6** | Implement operating system support for processes. |
| **LO7** | Implement file tables. |
| **LO8** | Implement system calls. |
| **LO9** | Implement virtual memory. |
| **LO10** | Use kernel development tools, including editors, code-browsing tools, a debugger, and Git, with increasing confidence. |
| **LO11** | Approach modifications to a real operating system with confidence in your ability to carry them out. |

<!-- syllabus:block b017 -->
## Graduate attributes

<!-- syllabus:block b018 -->
KBE = A knowledge base for engineering; PBA = Problem analysis; INV = Investigation; DES = Design; ETO = Use of engineering tools; ITW = Individual and team work; COM = Communication skills; PRO = Professionalism; ISE = Impact of engineering on society and the environment; EEQ = Ethics and equity; EPM = Economics and project management; LLL = Life-long learning.

<!-- syllabus:block b019 -->
I = introduced; D = developed; A = applied. — = no mapping recorded. Levels describe course experience, not student achievement grades.

<!-- syllabus:block b020 -->
| **KBE** | **PBA** | **INV** | **DES** | **ETO** | **ITW** | **COM** | **PRO** | **ISE** | **EEQ** | **EPM** | **LLL** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D | D | D | D | D | — | D | — | — | — | — | I |

<!-- syllabus:block b022 -->
### Accreditation units (AU)

<!-- syllabus:block b023 -->
MAT = Mathematics; NSC = Natural science; ESC = Engineering science; EDE = Engineering design; CST = Complementary studies. AU are distinct from academic credits.

<!-- syllabus:block b024 -->
| **Measure** | **MAT** | **NSC** | **ESC** | **EDE** | **CST** | **Total** |
| --- | --- | --- | --- | --- | --- | --- |
| Fraction (%) | 0% | 0% | 50% | 50% | 0% | **100%** |
| AU | 0 | 0 | 27.45 | 27.45 | 0 | **54.9** |

<!-- syllabus:block b026 -->
03  /  WEEKLY PLAN

<!-- syllabus:block b027 -->
## Weekly topics and course activities

<!-- syllabus:block b028 -->
| **Week** | **Topics, readings, activities** |
| --- | --- |
| Plan | Topics follow consecutive teaching-week groups in the [course calendar](<https://people.ece.ubc.ca/~os161/class-site/calendar.html>). Selected reading references are shown; the calendar provides the full readings and preparation videos. OSTEP refers to Operating Systems: Three Easy Pieces. \[Instructor: confirm pacing and current resources. Assignment deadline labels in the source are inconsistent; confirm weeks separately. The partial break week retains its paging session.\] |
| 01 | Operating-system motivation and technology trends. Reading: OSTEP 2; xv6 0 and 3. |
| 02 | Kernel startup and boot exercises; memory translation overview. Reading: xv6 1; booting reference. |
| 03 | Concurrency coordination; implementing semaphores. Reading: concurrency introduction, condition variables and Mesa semantics. |
| 04 | Atomic locks and synchronization patterns. Reading: multiprocessor-programming sections 9.2–9.5.1; concurrent structures and bounded buffers. |
| 05 | Scheduler policies; multilevel feedback queues. Reading: scheduling, lottery scheduling and Linux CFS. |
| 06 | Advanced scheduling and multiprocessors; scheduling consolidation. |
| 07 | System-call implementation, context switches, threads and file descriptors. Reading: xv6 2; OS161 call documentation. |
| 08 | Process creation and lifecycle: fork, exec, waitpid, exit; shared files and pipes. Reading: Unix process API. |
| 09 | Virtual addressing, paging and translation caches. Reading: memory allocation, address translation and page tables. |
| 10 | Paging continuation. Reading: advanced paging. |
| 11 | Disk-backed paging; Meltdown case study. |
| 12 | Filesystem organization, disks/SSDs, naming, recovery, journaling and log-structured designs. |
| 13 | Filesystem consolidation; ctFS paper/video. |
| Activities | [Programming sequence](<https://people.ece.ubc.ca/~os161/class-site/assignments.html>): A1 repository/build/debugging setup; A2 blocking locks and condition variables; A3 synchronization exercise; A4 file-handling system calls; A5 fork/exec; A6 virtual-memory implementation. \[Confirm assignment periods and lab preparation.\] |

<!-- syllabus:block b030 -->
04  /  ACTIVITIES AND ASSESSMENT

<!-- syllabus:block b031 -->
### Learning activities

<!-- syllabus:block b032 -->
\[Learning activities, preparation and participation expectations\]

<!-- syllabus:block b034 -->
## Assessments and grading

<!-- syllabus:block b035 -->
| **Assessment** | **Weight** | **Week or period** | **Outcomes** **/** **GAs** |
| --- | --- | --- | --- |
| \[Assessment\] | \[%\] | \[Week / period\] | \[LO IDs\]<br>\[GA codes\] |
| \[Assessment\] | \[%\] | \[Week / period\] | \[LO IDs\]<br>\[GA codes\] |
| \[Assessment\] | \[%\] | \[Week / period\] | \[LO IDs\]<br>\[GA codes\] |
| \[Assessment\] | \[%\] | \[Week / period\] | \[LO IDs\]<br>\[GA codes\] |
| \[Assessment\] | \[%\] | \[Week / period\] | \[LO IDs\]<br>\[GA codes\] |

<!-- syllabus:block b037 -->
Final grade: \[state the calculation, any dropped scores or rounding rules, and any minimum component requirements and their consequences\].

<!-- syllabus:block b039 -->
05  /  POLICIES

<!-- syllabus:block b040 -->
### Feedback and review of marked work

<!-- syllabus:block b041 -->
\[State when and where feedback will be available. Describe how and by when students can request a check of a marking error, what they must submit, and the scope of re-marking.\]

<!-- syllabus:block b042 -->
Students can request a formal review of final grades/standing: [UBC review of assigned standing](<https://vancouver.calendar.ubc.ca/campus-wide-policies-and-regulations/review-assigned-standing>)

<!-- syllabus:block b043 -->
### Late and missed work

<!-- syllabus:block b044 -->
| **Late submissions** | \[grace period, penalty, maximum lateness and submission process\] |
| --- | --- |
| **Missed in-class assessments** | \[notification route and available arrangements\] |
| **Missed laboratory/project work** | \[make-up or equivalent arrangements and essential requirements\] |

<!-- syllabus:block b045 -->
Approved academic concessions may change these arrangements. See academic concessions below. \[Specify which extensions, make-up assessments or reweighting arrangements are available in this course and any limits.\]

<!-- syllabus:block b046 -->
#### Academic integrity

<!-- syllabus:block b047 -->
Your submitted work must represent your own understanding and contributions. Follow the collaboration, resource and artificial intelligence (AI) rules for each assessment. Acknowledge sources, reused code and assistance. Do not fabricate results or present another person’s work as your own. Reusing previously assessed work requires prior approval and attribution. Suspected misconduct is addressed through UBC procedures.

<!-- syllabus:block b048 -->
Course-specific expectations: \[state what discussion, code sharing, shared data, collaboration and external resources are permitted; distinguish individual and group submissions\].

<!-- syllabus:block b049 -->
[Academic Misconduct by UBC Students](<https://vancouver.calendar.ubc.ca/campus-wide-policies-and-regulations/student-conduct-and-discipline/discipline-academic-misconduct/3-academic-misconduct-ubc-students>)

<!-- syllabus:block b050 -->
#### Generative AI usage

<!-- syllabus:block b051 -->
For assessed work, use generative AI only for the activities expressly permitted in the table and assessment instructions. This includes generative features in editors, coding assistants, search and translation tools. If a tool or use is not covered, then ask the teaching team before using it.

<!-- syllabus:block b052 -->
**Learning rationale:** \[explain how the permitted and restricted uses support the course outcomes\].

<!-- syllabus:block b053 -->
| **Assessment or stage** | **Permitted use and limits** | **Disclosure required** |
| --- | --- | --- |
| \[Exams and quizzes\] | \[State whether prohibited; specify exceptions, if any\] | \[None / specified record\] |
| \[Assignments and labs\] | \[Specify allowed tasks and prohibited generation of assessed work\] | \[Tool, task, affected parts and checks\] |
| \[Project stages\] | \[Specify permissions for each stage\] | \[Acknowledgement and any process evidence\] |

<!-- syllabus:block b055 -->
Where AI use is permitted, you remain responsible for the accuracy and attribution of your submission. Disclosure does not make a prohibited use acceptable. \[Specify whether prompts, interaction records or a no-use declaration are required.\]

<!-- syllabus:block b056 -->
Acknowledgement example: “I used \[tool and model/version, if known\] on \[date\] for \[task\]. I retained or adapted \[parts\]. I checked the result by \[tests, calculations or source verification\].”

<!-- syllabus:block b057 -->
Do not upload personal or confidential information, unpublished assessment questions, or others’ materials unless the necessary permissions and approved arrangements are in place.

<!-- syllabus:block b059 -->
06  /  COURSE MATERIALS AND RESOURCES

<!-- syllabus:block b060 -->
## Materials and laboratory work

<!-- syllabus:block b061 -->
#### Learning materials and costs

<!-- syllabus:block b062 -->
| **Resource or activity** | **Required****/****o****ptional** | **Estimated cost and access** |
| --- | --- | --- |
| Russ Cox et.al. : xv6 a simple, Unix-like teaching operating system: MIT: 2014 | Required | \[Cost and access\] |
| Russ Cox et.al. : xv6 source code booklet: MIT: 2014 | Required | \[Cost and access\] |
| R. Apraci-Dusseau and A. Arpaci-Dusseau : Operating Systems Three Easy Pieces: Apraci-Dusseau Books: 2018 | Required | \[Cost and access\] |
| \[Software / platform or none\] | \[Required / optional\] | \[Cost and access\] |
| \[Equipment / materials or none\] | \[Required / optional\] | \[Cost and access\] |

<!-- syllabus:block b064 -->
Estimated total required cost: \[CAD amount\]. \[State any approved exception relevant to a paid assessment platform.\] Technical requirements and help: \[device, software, connectivity and support\].

<!-- syllabus:block b065 -->
#### Laboratory experience and safety ([ECE safety and laboratory requirements](<https://eng-services.ece.ubc.ca/safety/>))

<!-- syllabus:block b066 -->
Laboratory format: Problem.  
Number of experiences: 12.  
Preparation and supervision: \[Preparation, group size and equipment access\].  
Safety instruction: No. Safety verification: No.  
Course safety arrangements: \[Training, hazards, room rules, checks and remediation or not applicable\].

<!-- syllabus:block b067 -->
07  /  STUDENT SUPPORT

<!-- syllabus:block b068 -->
## Support and course participation

<!-- syllabus:block b069 -->
#### Academic concessions

<!-- syllabus:block b070 -->
If illness, compassionate circumstances or conflicting responsibilities affect your work, then notify the instructor as soon as possible. Engineering students should use the appropriate Engineering Academic Services (EAS) concession form promptly, generally within 72 hours. In-term arrangements require instructor confirmation. For a missed final examination or end-of-term requirement, follow the EAS final-exam concession process; EAS decides these requests. Students from other faculties should contact their home advising office.

<!-- syllabus:block b071 -->
A self-declaration may support a first short acute illness or compassionate request under UBC policy. Submit sensitive supporting information through the appropriate advising process. Available course arrangements are described in the section on late and missed work.

<!-- syllabus:block b072 -->
[EAS academic concession procedures and forms](<https://academicservices.engineering.ubc.ca/exams-grades/academic-concession/>)

<!-- syllabus:block b073 -->
[UBC Academic Concession policy](<https://vancouver.calendar.ubc.ca/campus-wide-policies-and-regulations/academic-concession>)

<!-- syllabus:block b074 -->
#### Accessibility and accommodations

<!-- syllabus:block b075 -->
For disability-related accommodations, contact the Centre for Accessibility early and share your accommodation letter through its process. Please raise course participation barriers with the instructor. For religious observances, or cultural observances covered by UBC’s policy for First Nations, Métis and Inuit students, request accommodation as early as possible, normally at least 14 days ahead.

<!-- syllabus:block b076 -->
[Centre for Accessibility](<https://students.ubc.ca/about-student-services/centre-for-accessibility/>)

<!-- syllabus:block b077 -->
[Religious and Indigenous cultural observance accommodations](<https://vancouver.calendar.ubc.ca/campus-wide-policies-and-regulations/academic-accommodation-all-students-religious-observances-and-cultural-observances-first-nations>)

<!-- syllabus:block b078 -->
#### University values and policies

<!-- syllabus:block b079 -->
UBC provides resources to support student learning and to maintain healthy lifestyles but recognizes that sometimes crises arise and so there are additional resources to access including those for survivors of sexual violence. UBC values respect for the person and ideas of all members of the academic community. Harassment and discrimination are not tolerated nor is suppression of academic freedom.

<!-- syllabus:block b080 -->
UBC provides appropriate accommodation for students with disabilities and for religious, spiritual and cultural observances. UBC values academic honesty and students are expected to acknowledge the ideas generated by others and to uphold the highest academic standards in all of their actions.

<!-- syllabus:block b081 -->
[Details of the policies and how to access support are available here.](<https://senate.ubc.ca/vancouver/policies-resources-support-student-success/>)

<!-- syllabus:block b082 -->
#### ECE support

<!-- syllabus:block b083 -->
\[Add any course-specific learning support and unit resources.\]

<!-- syllabus:block b084 -->
ECE’s wellbeing page connects you with student support and learning resources. We expect respectful participation in class, laboratories, group work and online discussions.

<!-- syllabus:block b085 -->
[ECE student wellbeing and support](<https://ece.ubc.ca/student-life/student-wellness/>)

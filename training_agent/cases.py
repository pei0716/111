"""演示病例包。正式发布前应由麻醉教学专家逐例审核并补充指南版本。"""

CASES = [
    {
        "id": "elderly-hip-fracture",
        "title": "老年髋部骨折",
        "category": "老年麻醉",
        "difficulty": "中级",
        "estimated_minutes": 8,
        "focus": ["衰弱与容量评估", "抗凝核对", "术后谵妄预防"],
        "patient_profile": "82岁女性，股骨颈骨折，拟行髋关节置换。既往高血压、房颤，服用抗凝药；入院后疼痛明显。",
        "initial_assessment": "血压 156/88 mmHg，心率 96 次/分，SpO₂ 95%，轻度贫血。需要在镇痛、抗凝状态、容量和心肺储备之间做综合判断。",
        "questions": [
            {"id": "HIP-01", "prompt": "术前首先补充哪类关键信息？", "dimension": "风险识别", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "核对抗凝药最后服用时间、肾功能和活动耐量", "score": 25, "feedback": "有助于判断麻醉方式、出血风险和围术期停药计划。"},
                {"id": "B", "text": "只记录患者当前疼痛评分", "score": 8, "feedback": "疼痛重要，但不能替代抗凝、器官功能和心肺储备评估。"},
                {"id": "C", "text": "直接安排全身麻醉，不再补充评估", "score": 0, "critical_error": True, "feedback": "忽略抗凝和心肺储备可能导致严重围术期风险。"}
            ]},
            {"id": "HIP-02", "prompt": "关于术前镇痛，较合适的思路是什么？", "dimension": "麻醉决策", "max_score": 25, "recommended_option": "B", "options": [
                {"id": "A", "text": "仅等待手术，不做任何镇痛", "score": 0, "critical_error": True, "feedback": "持续疼痛会增加应激、谵妄和呼吸抑制风险。"},
                {"id": "B", "text": "采用多模式镇痛并根据老年和器官功能谨慎调整药物", "score": 25, "feedback": "兼顾疼痛控制和老年患者对镇静、呼吸抑制的敏感性。"},
                {"id": "C", "text": "优先使用大剂量镇静药使患者完全安静", "score": 5, "feedback": "过度镇静可能增加呼吸抑制和术后谵妄。"}
            ]},
            {"id": "HIP-03", "prompt": "发现患者出现低血压时，优先采取什么措施？", "dimension": "应急处置", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "确认监测可靠性，结合出血、容量和心功能判断后分层处理", "score": 25, "feedback": "老年患者低血压需要先识别原因，避免盲目快速扩容。"},
                {"id": "B", "text": "不复核原因，持续快速补液", "score": 6, "feedback": "心功能储备不足时可能造成容量负荷。"},
                {"id": "C", "text": "忽略低血压，只关注手术进度", "score": 0, "critical_error": True, "feedback": "持续低灌注可造成心、脑、肾等器官损伤。"}
            ]},
            {"id": "HIP-04", "prompt": "术后管理应重点关注什么？", "dimension": "用药与监测", "max_score": 25, "recommended_option": "C", "options": [
                {"id": "A", "text": "立即停止所有监测并常规使用镇静药", "score": 0, "critical_error": True, "feedback": "老年患者需要观察呼吸、循环、疼痛和意识变化。"},
                {"id": "B", "text": "只关注切口疼痛，不需复核抗凝计划", "score": 8, "feedback": "抗凝恢复和血栓出血平衡同样需要医生确认。"},
                {"id": "C", "text": "评估呼吸循环、疼痛、意识和谵妄风险，制定恢复计划", "score": 25, "feedback": "符合老年髋部骨折的综合恢复目标。"}
            ]}
        ]
    },
    {
        "id": "cesarean-section",
        "title": "剖宫产麻醉",
        "category": "产科麻醉",
        "difficulty": "中级",
        "estimated_minutes": 7,
        "focus": ["椎管内麻醉评估", "困难气道预案", "产后出血"],
        "patient_profile": "29岁初产妇，足月妊娠，因胎儿窘迫拟急诊剖宫产。无明确药物过敏史。",
        "initial_assessment": "患者清醒，血压 142/92 mmHg，胎心监护异常；近期进食情况和气道评估需要快速确认。",
        "questions": [
            {"id": "CS-01", "prompt": "术前最重要的快速核对是什么？", "dimension": "风险识别", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "确认母体生命体征、气道、凝血风险、进食情况和胎儿紧急程度", "score": 25, "feedback": "产科急诊需要同时关注母体、胎儿和误吸风险。"},
                {"id": "B", "text": "只等待完整实验室结果，暂缓所有准备", "score": 8, "feedback": "应按紧急程度并行完成必要评估和团队准备。"},
                {"id": "C", "text": "只询问是否害怕，不进行气道评估", "score": 0, "critical_error": True, "feedback": "可能错过急诊转全麻时的气道和误吸风险。"}
            ]},
            {"id": "CS-02", "prompt": "若无椎管内麻醉禁忌，方案应如何考虑？", "dimension": "麻醉决策", "max_score": 25, "recommended_option": "B", "options": [
                {"id": "A", "text": "所有急诊剖宫产均直接选择全身麻醉", "score": 8, "feedback": "需结合紧急程度、椎管内条件和母体情况决定。"},
                {"id": "B", "text": "结合分娩紧急程度和椎管内条件，准备区域麻醉并保留全麻预案", "score": 25, "feedback": "兼顾常见首选路径和失败或时间不足时的安全转换。"},
                {"id": "C", "text": "不向患者解释，直接执行既定方案", "score": 0, "critical_error": True, "feedback": "产妇仍应获得可理解的麻醉说明和必要确认。"}
            ]},
            {"id": "CS-03", "prompt": "出现产后出血趋势时，首先应做什么？", "dimension": "应急处置", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "启动团队协作，快速评估出血量、循环状态并准备复苏资源", "score": 25, "feedback": "产后出血处理强调早识别、早呼叫和资源准备。"},
                {"id": "B", "text": "等待出血自行停止", "score": 0, "critical_error": True, "feedback": "延误处理可能迅速进展为失血性休克。"},
                {"id": "C", "text": "只增加镇静深度", "score": 3, "feedback": "不能解决出血和循环问题。"}
            ]},
            {"id": "CS-04", "prompt": "术后与产妇沟通时，应该包括什么？", "dimension": "用药与监测", "max_score": 25, "recommended_option": "C", "options": [
                {"id": "A", "text": "只说明手术结束，不解释麻醉恢复和疼痛处理", "score": 6, "feedback": "患者需要知道恢复、疼痛和需要立即报告的症状。"},
                {"id": "B", "text": "用大量术语说明所有罕见并发症", "score": 10, "feedback": "信息应与患者相关并确保理解。"},
                {"id": "C", "text": "说明麻醉恢复、疼痛方案、活动注意事项和异常症状报告方式", "score": 25, "feedback": "有助于患者参与安全恢复。"}
            ]}
        ]
    },
    {
        "id": "difficult-airway",
        "title": "困难气道",
        "category": "气道管理",
        "difficulty": "高级",
        "estimated_minutes": 9,
        "focus": ["气道评估", "清醒气道策略", "失败气道流程"],
        "patient_profile": "46岁男性，颈部活动受限，既往有困难插管记录，拟行择期颈部手术。",
        "initial_assessment": "患者可配合，Mallampati 分级较高，张口受限；需要在诱导前完成团队沟通和气道设备准备。",
        "questions": [
            {"id": "DA-01", "prompt": "该病例最重要的初始判断是什么？", "dimension": "风险识别", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "预判插管和通气困难，核对既往记录并制定备选路径", "score": 25, "feedback": "困难气道管理的核心是提前识别和准备，而不是依赖一次尝试。"},
                {"id": "B", "text": "只准备常规喉镜，困难时再临时处理", "score": 0, "critical_error": True, "feedback": "缺少预案会增加低氧和反复操作风险。"},
                {"id": "C", "text": "忽略既往记录，因为本次手术不同", "score": 5, "feedback": "既往困难插管是重要的个体风险证据。"}
            ]},
            {"id": "DA-02", "prompt": "选择气道策略时应优先考虑什么？", "dimension": "麻醉决策", "max_score": 25, "recommended_option": "B", "options": [
                {"id": "A", "text": "深度麻醉后反复尝试直接插管", "score": 0, "critical_error": True, "feedback": "可能在失去自主呼吸后陷入无法通气困境。"},
                {"id": "B", "text": "根据风险和患者配合情况考虑清醒气道方案，并准备备用设备和人员", "score": 25, "feedback": "保留自主呼吸和准备备选路径是重要安全原则。"},
                {"id": "C", "text": "只依赖最熟悉的设备", "score": 8, "feedback": "设备熟悉重要，但不能替代完整策略。"}
            ]},
            {"id": "DA-03", "prompt": "首次插管失败且氧合下降时，下一步应如何处理？", "dimension": "应急处置", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "停止无效重复尝试，呼叫支援并按困难气道流程优先恢复氧合", "score": 25, "feedback": "优先恢复氧合，避免反复创伤性操作。"},
                {"id": "B", "text": "继续重复同一方法直到成功", "score": 0, "critical_error": True, "feedback": "会延误氧合恢复并增加气道损伤。"},
                {"id": "C", "text": "立即结束麻醉记录，不再处理气道", "score": 0, "critical_error": True, "feedback": "不符合危急气道事件的基本处置要求。"}
            ]},
            {"id": "DA-04", "prompt": "完成气道建立后还应记录什么？", "dimension": "用药与监测", "max_score": 25, "recommended_option": "C", "options": [
                {"id": "A", "text": "只记录最终成功，不记录过程", "score": 5, "feedback": "缺少过程记录会影响后续照护。"},
                {"id": "B", "text": "只记录设备名称", "score": 8, "feedback": "还需要记录困难程度和后续警示。"},
                {"id": "C", "text": "记录困难经过、使用设备、气道损伤情况并向患者交代", "score": 25, "feedback": "有助于患者未来麻醉和团队交接。"}
            ]}
        ]
    },
    {
        "id": "obesity-osa",
        "title": "肥胖合并睡眠呼吸暂停",
        "category": "呼吸管理",
        "difficulty": "中级",
        "estimated_minutes": 8,
        "focus": ["预氧合", "阿片敏感性", "术后呼吸监测"],
        "patient_profile": "52岁男性，BMI 36 kg/m²，已诊断阻塞性睡眠呼吸暂停，拟行腹腔镜手术。",
        "initial_assessment": "患者平时使用无创通气设备但依从性一般，静息 SpO₂ 94%；需要关注通气、体位和镇痛方式。",
        "questions": [
            {"id": "OSA-01", "prompt": "术前应重点补充什么信息？", "dimension": "风险识别", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "确认呼吸暂停严重程度、设备使用情况和既往麻醉呼吸事件", "score": 25, "feedback": "这些信息直接影响气道和术后监护计划。"},
                {"id": "B", "text": "只记录 BMI，不询问睡眠呼吸情况", "score": 5, "feedback": "BMI 不能替代 OSA 严重程度评估。"},
                {"id": "C", "text": "按普通患者处理", "score": 0, "critical_error": True, "feedback": "可能低估镇静和阿片相关呼吸抑制。"}
            ]},
            {"id": "OSA-02", "prompt": "麻醉和镇痛计划应体现什么原则？", "dimension": "麻醉决策", "max_score": 25, "recommended_option": "B", "options": [
                {"id": "A", "text": "优先大量使用阿片保证完全无痛", "score": 0, "critical_error": True, "feedback": "OSA 患者对阿片呼吸抑制风险更高。"},
                {"id": "B", "text": "采用多模式镇痛，减少不必要的镇静和阿片暴露", "score": 25, "feedback": "兼顾疼痛控制和呼吸安全。"},
                {"id": "C", "text": "术后不提供镇痛，避免所有药物", "score": 6, "feedback": "疼痛本身也会影响呼吸和恢复。"}
            ]},
            {"id": "OSA-03", "prompt": "拔管和转运时应如何准备？", "dimension": "应急处置", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "充分恢复、合适体位，备好患者平时使用的呼吸支持设备并加强观察", "score": 25, "feedback": "减少上气道塌陷和恢复期低氧风险。"},
                {"id": "B", "text": "达到手术结束就立即平卧转运", "score": 0, "critical_error": True, "feedback": "可能诱发气道阻塞和低氧。"},
                {"id": "C", "text": "只确认患者能睁眼，不评估呼吸", "score": 6, "feedback": "意识恢复不等于呼吸安全。"}
            ]},
            {"id": "OSA-04", "prompt": "术后观察重点是什么？", "dimension": "用药与监测", "max_score": 25, "recommended_option": "C", "options": [
                {"id": "A", "text": "常规病房观察，不需要额外计划", "score": 5, "feedback": "需根据风险和机构条件加强呼吸观察。"},
                {"id": "B", "text": "只观察疼痛，不观察镇静程度", "score": 7, "feedback": "镇静和呼吸抑制常同时出现。"},
                {"id": "C", "text": "持续关注氧合、通气、镇静和阿片使用，必要时升级监护", "score": 25, "feedback": "符合 OSA 患者恢复期安全重点。"}
            ]}
        ]
    },
    {
        "id": "heart-failure",
        "title": "心功能不全",
        "category": "循环管理",
        "difficulty": "高级",
        "estimated_minutes": 9,
        "focus": ["容量状态", "诱导期循环", "术后心衰风险"],
        "patient_profile": "68岁男性，射血分数降低，拟行腹部手术；近期活动耐量下降，正在使用多种心血管药物。",
        "initial_assessment": "患者有气促和下肢水肿，血压 136/78 mmHg。需要确认心衰稳定性、容量状态和手术紧迫程度。",
        "questions": [
            {"id": "HF-01", "prompt": "决定是否继续手术前应优先评估什么？", "dimension": "风险识别", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "判断心衰是否代偿、近期症状变化和手术紧迫程度", "score": 25, "feedback": "未稳定的心衰可能需要先优化或调整手术计划。"},
                {"id": "B", "text": "只看一次血压正常就继续", "score": 5, "feedback": "血压正常不能代表心衰稳定。"},
                {"id": "C", "text": "忽略气促和水肿，因为患者已知心脏病", "score": 0, "critical_error": True, "feedback": "症状变化可能提示失代偿。"}
            ]},
            {"id": "HF-02", "prompt": "麻醉计划应如何降低诱导期风险？", "dimension": "麻醉决策", "max_score": 25, "recommended_option": "B", "options": [
                {"id": "A", "text": "快速大量补液以预防所有低血压", "score": 4, "feedback": "可能加重容量负荷和肺水肿。"},
                {"id": "B", "text": "根据容量状态谨慎调整，准备血流动力学监测和支持策略", "score": 25, "feedback": "需在维持灌注与避免容量超负荷之间平衡。"},
                {"id": "C", "text": "完全不使用任何血管活性支持", "score": 6, "feedback": "支持策略应根据患者状态和团队能力预先准备。"}
            ]},
            {"id": "HF-03", "prompt": "出现低氧、湿啰音和血压下降时，优先如何处理？", "dimension": "应急处置", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "呼叫支援并同时评估肺水肿、循环原因和通气氧合，分层处理", "score": 25, "feedback": "需要同步识别心衰恶化和其他可逆原因。"},
                {"id": "B", "text": "继续大量快速补液", "score": 0, "critical_error": True, "feedback": "可能进一步加重肺水肿。"},
                {"id": "C", "text": "只提高吸入氧浓度，不处理循环问题", "score": 6, "feedback": "氧疗不能替代病因和循环处理。"}
            ]},
            {"id": "HF-04", "prompt": "术后转运和恢复期应重点交接什么？", "dimension": "用药与监测", "max_score": 25, "recommended_option": "C", "options": [
                {"id": "A", "text": "只交接手术名称", "score": 3, "feedback": "无法支持高风险患者连续监护。"},
                {"id": "B", "text": "交接麻醉药物即可", "score": 7, "feedback": "还需交接容量、循环、呼吸和后续计划。"},
                {"id": "C", "text": "交接循环趋势、容量处理、支持药物和需要升级监护的阈值", "score": 25, "feedback": "有助于早识别术后心衰恶化。"}
            ]}
        ]
    },
    {
        "id": "renal-insufficiency",
        "title": "肾功能不全",
        "category": "器官功能",
        "difficulty": "中级",
        "estimated_minutes": 8,
        "focus": ["电解质与容量", "药物蓄积", "透析时机"],
        "patient_profile": "59岁女性，慢性肾功能不全，拟行择期骨科手术；近期透析安排和用药需要核对。",
        "initial_assessment": "存在贫血和轻度水肿，最新化验单距今较久；必须先确认电解质、容量状态和最近透析情况。",
        "questions": [
            {"id": "RI-01", "prompt": "术前必须优先补充哪类资料？", "dimension": "风险识别", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "最新肾功能、电解质、容量状态、透析方式和最近透析时间", "score": 25, "feedback": "这些资料会影响手术时机、麻醉计划和药物选择。"},
                {"id": "B", "text": "只记录尿量，不复查电解质", "score": 7, "feedback": "尿量不能代表全部风险。"},
                {"id": "C", "text": "直接按普通患者给药", "score": 0, "critical_error": True, "feedback": "可能出现药物蓄积和电解质相关风险。"}
            ]},
            {"id": "RI-02", "prompt": "药物选择应遵循什么原则？", "dimension": "麻醉决策", "max_score": 25, "recommended_option": "B", "options": [
                {"id": "A", "text": "所有药物均按常规剂量和间隔使用", "score": 0, "critical_error": True, "feedback": "肾清除下降可能造成蓄积或延迟恢复。"},
                {"id": "B", "text": "核对肾清除、代谢途径和相互作用，按患者状态调整方案", "score": 25, "feedback": "强调个体化和药物安全。"},
                {"id": "C", "text": "为避免风险完全停用所有药物", "score": 5, "feedback": "需要区分必须继续和需要调整的药物。"}
            ]},
            {"id": "RI-03", "prompt": "发现明显高钾或容量超负荷时，下一步应如何做？", "dimension": "应急处置", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "暂停非紧急流程，呼叫相关团队并按结果处理电解质和容量问题", "score": 25, "feedback": "严重电解质或容量问题需要先稳定患者。"},
                {"id": "B", "text": "不复核化验，照常诱导", "score": 0, "critical_error": True, "feedback": "可能诱发致命心律失常或循环恶化。"},
                {"id": "C", "text": "只增加镇静药", "score": 0, "critical_error": True, "feedback": "不能解决高钾和容量问题。"}
            ]},
            {"id": "RI-04", "prompt": "术后应重点安排什么？", "dimension": "用药与监测", "max_score": 25, "recommended_option": "C", "options": [
                {"id": "A", "text": "只关注疼痛，不复查电解质", "score": 4, "feedback": "电解质和容量变化可能影响恢复。"},
                {"id": "B", "text": "立刻恢复全部术前药物，不需复核", "score": 5, "feedback": "需要结合肾功能和术后状态。"},
                {"id": "C", "text": "安排肾功能、电解质、容量和药物恢复计划的连续交接", "score": 25, "feedback": "保障术后器官功能和用药安全。"}
            ]}
        ]
    },
    {
        "id": "pediatric-anesthesia",
        "title": "儿童麻醉",
        "category": "儿科麻醉",
        "difficulty": "中级",
        "estimated_minutes": 7,
        "focus": ["体重与用药核对", "气道与体温", "家属沟通"],
        "patient_profile": "5岁儿童，拟行日间手术。既往无重大疾病，但近期有上呼吸道感染症状。",
        "initial_assessment": "体重记录需要复核，存在轻咳和鼻塞；家属焦虑，希望尽快完成手术。",
        "questions": [
            {"id": "PED-01", "prompt": "术前首先要确认什么？", "dimension": "风险识别", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "核对准确体重、禁食、感染症状和既往麻醉史", "score": 25, "feedback": "儿童用药、气道和手术时机均依赖这些信息。"},
                {"id": "B", "text": "只询问家属是否同意，不复核体重", "score": 3, "feedback": "体重是儿童用药和设备准备的重要基础。"},
                {"id": "C", "text": "忽略近期感染，按成人流程处理", "score": 0, "critical_error": True, "feedback": "儿童近期呼吸道症状可能改变麻醉风险。"}
            ]},
            {"id": "PED-02", "prompt": "麻醉准备的重点是什么？", "dimension": "麻醉决策", "max_score": 25, "recommended_option": "B", "options": [
                {"id": "A", "text": "用成人规格设备并按成人经验估计药物", "score": 0, "critical_error": True, "feedback": "儿童设备和用药必须根据年龄、体重和状态核对。"},
                {"id": "B", "text": "按体重和年龄核对设备、药物与气道方案，并准备体温管理", "score": 25, "feedback": "体现儿童麻醉的基本安全准备。"},
                {"id": "C", "text": "只准备诱导药物，不准备备用气道设备", "score": 5, "feedback": "儿童气道变化快，需有备用方案。"}
            ]},
            {"id": "PED-03", "prompt": "术中出现气道阻塞时，首先怎么做？", "dimension": "应急处置", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "呼叫支援并立即评估气道、通气和氧合，采取基础纠正措施", "score": 25, "feedback": "儿童气道事件需要快速识别和分层处理。"},
                {"id": "B", "text": "只加深麻醉观察是否自行缓解", "score": 4, "feedback": "可能延误低氧处理。"},
                {"id": "C", "text": "停止所有监测等待恢复", "score": 0, "critical_error": True, "feedback": "会掩盖快速恶化。"}
            ]},
            {"id": "PED-04", "prompt": "与家属沟通时应如何处理？", "dimension": "用药与监测", "max_score": 25, "recommended_option": "C", "options": [
                {"id": "A", "text": "只告知手术顺利，不说明恢复期观察", "score": 5, "feedback": "家属需要知道恢复期重点。"},
                {"id": "B", "text": "用成人术语快速完成沟通", "score": 7, "feedback": "应使用家属能理解的语言。"},
                {"id": "C", "text": "解释麻醉过程、感染症状影响、疼痛和回家后的警示信号", "score": 25, "feedback": "帮助家属参与儿童安全恢复。"}
            ]}
        ]
    },
    {
        "id": "emergency-trauma",
        "title": "急诊创伤",
        "category": "急诊麻醉",
        "difficulty": "高级",
        "estimated_minutes": 9,
        "focus": ["损伤控制", "饱胃与气道", "失血性休克"],
        "patient_profile": "37岁男性，交通事故后腹部创伤，拟急诊手术；到院时间短，进食情况不详。",
        "initial_assessment": "患者烦躁，皮肤湿冷，血压 92/58 mmHg，心率 124 次/分。需要同步处理气道、呼吸和循环问题。",
        "questions": [
            {"id": "TR-01", "prompt": "接诊后的优先顺序是什么？", "dimension": "风险识别", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "按创伤初始评估优先处理气道、呼吸、循环并明确出血风险", "score": 25, "feedback": "急诊创伤强调并行评估和生命威胁优先。"},
                {"id": "B", "text": "先完成所有详细病史再处理循环", "score": 6, "feedback": "病史重要，但不能延误生命支持。"},
                {"id": "C", "text": "直接进入手术，不做初始评估", "score": 0, "critical_error": True, "feedback": "可能错过可逆的立即生命威胁。"}
            ]},
            {"id": "TR-02", "prompt": "气道管理计划应如何考虑？", "dimension": "麻醉决策", "max_score": 25, "recommended_option": "B", "options": [
                {"id": "A", "text": "将患者视为已充分禁食，按择期流程诱导", "score": 0, "critical_error": True, "feedback": "急诊创伤应按饱胃和误吸高风险准备。"},
                {"id": "B", "text": "按饱胃高风险准备快速气道方案，同时准备困难气道和复苏资源", "score": 25, "feedback": "兼顾误吸、气道和循环风险。"},
                {"id": "C", "text": "只准备镇静药，不准备气道设备", "score": 0, "critical_error": True, "feedback": "不符合急诊气道安全要求。"}
            ]},
            {"id": "TR-03", "prompt": "循环不稳定时最重要的处置思路是什么？", "dimension": "应急处置", "max_score": 25, "recommended_option": "A", "options": [
                {"id": "A", "text": "启动创伤团队和输血复苏流程，控制出血并持续评估反应", "score": 25, "feedback": "需要快速控制出血并建立协作复苏。"},
                {"id": "B", "text": "只使用大量晶体液，不寻找出血来源", "score": 6, "feedback": "可能稀释凝血并延误出血控制。"},
                {"id": "C", "text": "等待血压自行恢复", "score": 0, "critical_error": True, "feedback": "会延误休克处理。"}
            ]},
            {"id": "TR-04", "prompt": "术后交接需要突出什么？", "dimension": "用药与监测", "max_score": 25, "recommended_option": "C", "options": [
                {"id": "A", "text": "只交接手术完成，不说明复苏过程", "score": 3, "feedback": "无法支持连续复苏。"},
                {"id": "B", "text": "只交接麻醉药物名称", "score": 6, "feedback": "还需说明创伤、出血和器官支持。"},
                {"id": "C", "text": "交接出血与复苏、气道、器官支持、监测目标和再次恶化信号", "score": 25, "feedback": "有助于急诊创伤术后连续管理。"}
            ]}
        ]
    }
]

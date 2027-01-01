import type { Language } from "./types";

export const LANGUAGE_META: Record<
  Language,
  { label: string; shortLabel: string; dir: "ltr" | "rtl" }
> = {
  en: { label: "English", shortLabel: "EN", dir: "ltr" },
  "ar-msa": { label: "العربية الفصحى", shortLabel: "فصحى", dir: "rtl" },
  "ar-eg": { label: "العامية المصرية", shortLabel: "مصري", dir: "rtl" },
};

export interface Dictionary {
  appName: string;
  tagline: string;
  heroTitle: string;
  heroSubtitle: string;
  getStarted: string;
  signIn: string;
  signUp: string;
  signOut: string;
  resetPassword: string;
  nav: {
    dashboard: string;
    generate: string;
    brands: string;
    history: string;
    settings: string;
    admin: string;
  };
  features: {
    brandAwareTitle: string;
    brandAwareDesc: string;
    byokTitle: string;
    byokDesc: string;
    multilingualTitle: string;
    multilingualDesc: string;
  };
  auth: {
    title: string;
    email: string;
    password: string;
    displayName: string;
    submitSignIn: string;
    submitSignUp: string;
    submitReset: string;
    checkEmail: string;
    notConfigured: string;
    needAccount: string;
    haveAccount: string;
    forgotPassword: string;
    backToSignIn: string;
  };
  dashboard: {
    welcome: string;
    subtitle: string;
    checklistTitle: string;
    stepKey: string;
    stepKeyDesc: string;
    stepBrand: string;
    stepBrandDesc: string;
    stepGenerate: string;
    stepGenerateDesc: string;
    done: string;
    todo: string;
    brandsCount: string;
    generationsCount: string;
    apiKeyStatus: string;
    configured: string;
    missing: string;
  };
  settings: {
    title: string;
    profileTitle: string;
    displayName: string;
    preferredLanguage: string;
    saveProfile: string;
    profileSaved: string;
    byokTitle: string;
    byokDesc: string;
    keyInputLabel: string;
    keyPlaceholder: string;
    validateAndSave: string;
    revokeKey: string;
    keySaved: string;
    keyRevoked: string;
    keyStatusValid: string;
    keyStatusMissing: string;
  };
  brands: {
    title: string;
    subtitle: string;
    newBrand: string;
    editBrand: string;
    name: string;
    description: string;
    audience: string;
    tone: string;
    language: string;
    guidance: string;
    visualNotes: string;
    save: string;
    cancel: string;
    edit: string;
    remove: string;
    empty: string;
  };
  generate: {
    title: string;
    subtitle: string;
    brand: string;
    language: string;
    tone: string;
    model: string;
    variations: string;
    brief: string;
    briefPlaceholder: string;
    constraints: string;
    constraintsPlaceholder: string;
    submit: string;
    generating: string;
    needBrand: string;
    needKey: string;
    resultsTitle: string;
    editorTitle: string;
    saveEdits: string;
    saved: string;
    copy: string;
    copied: string;
    useVariation: string;
  };
  history: {
    title: string;
    subtitle: string;
    searchPlaceholder: string;
    allBrands: string;
    allStatuses: string;
    empty: string;
    regenerate: string;
    remove: string;
    snapshot: string;
    prev: string;
    next: string;
  };
  admin: {
    title: string;
    subtitle: string;
    totalUsers: string;
    totalBrands: string;
    activeKeys: string;
    totalGenerations: string;
    successRate: string;
    failed: string;
    byModel: string;
    byLanguage: string;
    forbidden: string;
  };
  common: {
    loading: string;
    error: string;
    authRequired: string;
  };
}

export const DICTIONARIES: Record<Language, Dictionary> = {
  en: {
    appName: "Basari AI",
    tagline: "Brand-aware Instagram content studio",
    heroTitle: "On-brand Instagram captions & hashtags — powered by your own OpenAI or Gemini key.",
    heroSubtitle:
      "Manage brand kits, generate tailored variations in English, Modern Standard Arabic, and Egyptian Arabic, edit before posting, and keep every generation in your history.",
    getStarted: "Get started",
    signIn: "Sign in",
    signOut: "Sign out",
    signUp: "Create account",
    resetPassword: "Reset password",
    nav: {
      dashboard: "Dashboard",
      generate: "Generate",
      brands: "Brands",
      history: "History",
      settings: "Settings",
      admin: "Admin",
    },
    features: {
      brandAwareTitle: "Brand-aware memory",
      brandAwareDesc:
        "Save audience, tone, language, and guidance once per brand and reuse it across every post.",
      byokTitle: "Your key, your control",
      byokDesc:
        "Bring your own OpenAI (default) or Google Gemini API key. Keys are validated server-side, stored in Vault, and never sent back to the browser.",
      multilingualTitle: "English, MSA & Egyptian Arabic",
      multilingualDesc:
        "First-class RTL support and dialect-aware Instagram captions built in from day one.",
    },
    auth: {
      title: "Sign in to Basari AI",
      email: "Email address",
      password: "Password",
      displayName: "Display name",
      submitSignIn: "Sign in",
      submitSignUp: "Create account",
      submitReset: "Send reset link",
      checkEmail: "Check your email inbox to confirm and continue.",
      notConfigured:
        "Supabase Auth is not configured in this environment yet. Set NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY to enable live sign-in.",
      needAccount: "Need an account? Sign up",
      haveAccount: "Already have an account? Sign in",
      forgotPassword: "Forgot password?",
      backToSignIn: "Back to sign in",
    },
    dashboard: {
      welcome: "Welcome back",
      subtitle: "Your Instagram content workspace at a glance.",
      checklistTitle: "Launch checklist",
      stepKey: "Connect an AI API key (OpenAI or Gemini)",
      stepKeyDesc: "Validate and store your key securely in Vault.",
      stepBrand: "Create your first brand kit",
      stepBrandDesc: "Define audience, tone, language, and guidance.",
      stepGenerate: "Generate your first Instagram post",
      stepGenerateDesc: "Create caption & hashtag variations and save edits.",
      done: "Done",
      todo: "To do",
      brandsCount: "Brand kits",
      generationsCount: "Saved generations",
      apiKeyStatus: "BYOK AI keys",
      configured: "Connected",
      missing: "Not connected",
    },
    settings: {
      title: "Settings",
      profileTitle: "Profile",
      displayName: "Display name",
      preferredLanguage: "Interface language",
      saveProfile: "Save profile",
      profileSaved: "Profile updated.",
      byokTitle: "AI Provider API keys (BYOK)",
      byokDesc:
        "Your keys are validated server-side and encrypted in Supabase Vault. Basari AI never displays stored keys again or falls back to a shared key. Consumer ChatGPT Go / Gemini Pro subscriptions do not include API keys — use an OpenAI or Gemini API key.",
      keyInputLabel: "New or replacement API key",
      keyPlaceholder: "sk-... or AIza...",
      validateAndSave: "Validate & save key",
      revokeKey: "Revoke key",
      keySaved: "API key validated and saved.",
      keyRevoked: "API key revoked.",
      keyStatusValid: "Active key ending in",
      keyStatusMissing: "No active key connected.",
    },
    brands: {
      title: "Brand kits",
      subtitle: "Define reusable brand context for every Instagram post.",
      newBrand: "New brand kit",
      editBrand: "Edit brand kit",
      name: "Brand name",
      description: "Description",
      audience: "Target audience",
      tone: "Tone of voice",
      language: "Default output language",
      guidance: "Generation guidance",
      visualNotes: "Visual style notes (optional)",
      save: "Save brand",
      cancel: "Cancel",
      edit: "Edit",
      remove: "Delete",
      empty: "No brands yet. Create your first brand kit to start generating posts.",
    },
    generate: {
      title: "Instagram Studio",
      subtitle: "Generate caption & hashtag variations using your brand context.",
      brand: "Brand",
      language: "Output language",
      tone: "Tone override (optional)",
      model: "Model",
      variations: "Variations",
      brief: "Post brief",
      briefPlaceholder: "Describe the offer, announcement, or story for this Instagram post...",
      constraints: "Constraints (optional)",
      constraintsPlaceholder: "Max length, avoid emojis, include a specific CTA...",
      submit: "Generate variations",
      generating: "Generating...",
      needBrand: "Create a brand kit first before generating content.",
      needKey: "Connect an API key for the selected provider in Settings before generating.",
      resultsTitle: "Generated variations",
      editorTitle: "Review, edit & save",
      saveEdits: "Save edits",
      saved: "Edits saved to history.",
      copy: "Copy",
      copied: "Copied!",
      useVariation: "Load in editor",
    },
    history: {
      title: "Generation history",
      subtitle: "Search, review, edit, or regenerate past Instagram posts.",
      searchPlaceholder: "Search briefs or captions...",
      allBrands: "All brands",
      allStatuses: "All statuses",
      empty: "No generations match your filters yet.",
      regenerate: "Regenerate",
      remove: "Delete",
      snapshot: "Brand snapshot",
      prev: "Previous",
      next: "Next",
    },
    admin: {
      title: "Platform analytics",
      subtitle: "Aggregate-only Super Admin metrics (no keys or private content).",
      totalUsers: "Users",
      totalBrands: "Brands",
      activeKeys: "Active BYOK keys",
      totalGenerations: "Total generations",
      successRate: "Success rate",
      failed: "Failed",
      byModel: "By model",
      byLanguage: "By language",
      forbidden: "Super Admin access is required to view platform analytics.",
    },
    common: {
      loading: "Loading...",
      error: "Something went wrong.",
      authRequired: "Please sign in to continue.",
    },
  },
  "ar-msa": {
    appName: "بصري AI",
    tagline: "استوديو محتوى إنستغرام المخصص لهوية علامتك",
    heroTitle: "كابشنات وهاشتاجات إنستغرام متوافقة مع علامتك التجارية — باستخدام مفتاح OpenAI أو Gemini الخاص بك.",
    heroSubtitle:
      "أنشئ هويات علاماتك التجارية، وولّد صياغات متعددة بالعربية الفصحى والعامية المصرية والإنجليزية، وعدّلها قبل النشر واحفظ سجلّك بالكامل.",
    getStarted: "ابدأ الآن",
    signIn: "تسجيل الدخول",
    signOut: "تسجيل الخروج",
    signUp: "إنشاء حساب",
    resetPassword: "استعادة كلمة المرور",
    nav: {
      dashboard: "لوحة التحكم",
      generate: "توليد المحتوى",
      brands: "العلامات",
      history: "السجل",
      settings: "الإعدادات",
      admin: "الإدارة",
    },
    features: {
      brandAwareTitle: "سياق علامة تجارية دائم",
      brandAwareDesc:
        "احفظ الجمهور ونبرة الصوت واللغة والإرشادات مرة واحدة لكل علامة وأعد استخدامها في كل منشور.",
      byokTitle: "مفتاحك تحت سيطرتك",
      byokDesc:
        "استخدم مفتاح OpenAI (الافتراضي) أو Google Gemini الخاص بك. يتم التحقق من المفتاح وتخزينه في الخادم داخل Vault ولا يُعاد للمتصفح أبدًا.",
      multilingualTitle: "العربية الفصحى والمصرية والإنجليزية",
      multilingualDesc: "دعم كامل لاتجاه RTL وتوليد محتوى مخصص لكل لغة ولهجة منذ اليوم الأول.",
    },
    auth: {
      title: "تسجيل الدخول إلى بصري AI",
      email: "البريد الإلكتروني",
      password: "كلمة المرور",
      displayName: "الاسم المعروض",
      submitSignIn: "دخول",
      submitSignUp: "إنشاء حساب",
      submitReset: "إرسال رابط الاستعادة",
      checkEmail: "تحقق من بريدك الإلكتروني لإكمال الخطوة التالية.",
      notConfigured:
        "مصادقة Supabase غير مهيأة في هذه البيئة بعد. أضف NEXT_PUBLIC_SUPABASE_URL و NEXT_PUBLIC_SUPABASE_ANON_KEY لتفعيل تسجيل الدخول.",
      needAccount: "ليس لديك حساب؟ أنشئ حسابًا",
      haveAccount: "لديك حساب بالفعل؟ سجّل الدخول",
      forgotPassword: "نسيت كلمة المرور؟",
      backToSignIn: "العودة لتسجيل الدخول",
    },
    dashboard: {
      welcome: "مرحبًا بعودتك",
      subtitle: "نظرة سريعة على مساحة محتوى إنستغرام الخاصة بك.",
      checklistTitle: "خطوات البداية",
      stepKey: "اربط مفتاح OpenAI أو Gemini",
      stepKeyDesc: "تحقق من المفتاح واحفظه بأمان في Vault.",
      stepBrand: "أنشئ أول هوية علامة تجارية",
      stepBrandDesc: "حدد الجمهور والنبرة واللغة والإرشادات.",
      stepGenerate: "ولّد أول منشور إنستغرام",
      stepGenerateDesc: "احصل على عدة صياغات وعدّلها واحفظها في السجل.",
      done: "مكتمل",
      todo: "متبقٍ",
      brandsCount: "العلامات التجارية",
      generationsCount: "المنشورات المحفوظة",
      apiKeyStatus: "مفاتيح الذكاء الاصطناعي",
      configured: "مرتبط",
      missing: "غير مرتبط",
    },
    settings: {
      title: "الإعدادات",
      profileTitle: "الملف الشخصي",
      displayName: "الاسم المعروض",
      preferredLanguage: "لغة الواجهة",
      saveProfile: "حفظ الملف",
      profileSaved: "تم تحديث الملف الشخصي.",
      byokTitle: "مفاتيح مزودي الذكاء الاصطناعي (BYOK)",
      byokDesc:
        "يتم التحقق من المفاتيح عبر الخادم وحفظها مشفرة في Supabase Vault. لا يُعرض المفتاح المخزن مرة أخرى أبدًا. اشتراكات ChatGPT Go وGemini Pro الشخصية لا تشمل مفاتيح API.",
      keyInputLabel: "مفتاح API جديد أو بديل",
      keyPlaceholder: "sk-... أو AIza...",
      validateAndSave: "التحقق والحفظ",
      revokeKey: "إلغاء المفتاح",
      keySaved: "تم التحقق من المفتاح وحفظه.",
      keyRevoked: "تم إلغاء المفتاح.",
      keyStatusValid: "مفتاح نشط ينتهي بـ",
      keyStatusMissing: "لا يوجد مفتاح نشط.",
    },
    brands: {
      title: "العلامات التجارية",
      subtitle: "احفظ سياق كل علامة لإعادة استخدامه في منشورات إنستغرام.",
      newBrand: "علامة جديدة",
      editBrand: "تعديل العلامة",
      name: "اسم العلامة",
      description: "الوصف",
      audience: "الجمهور المستهدف",
      tone: "نبرة الصوت",
      language: "لغة التوليد الافتراضية",
      guidance: "إرشادات التوليد",
      visualNotes: "ملاحظات الأسلوب البصري (اختياري)",
      save: "حفظ العلامة",
      cancel: "إلغاء",
      edit: "تعديل",
      remove: "حذف",
      empty: "لا توجد علامات بعد. أنشئ أول علامة للبدء.",
    },
    generate: {
      title: "استوديو إنستغرام",
      subtitle: "ولّد صياغات كابشن وهاشتاج متوافقة مع هوية علامتك.",
      brand: "العلامة",
      language: "لغة المحتوى",
      tone: "تعديل النبرة (اختياري)",
      model: "النموذج",
      variations: "عدد الصياغات",
      brief: "وصف المنشور",
      briefPlaceholder: "اكتب فكرة المنشور أو العرض أو الإعلان...",
      constraints: "قيود إضافية (اختياري)",
      constraintsPlaceholder: "طول محدد، بدون إيموجي، دعوة محددة لاتخاذ إجراء...",
      submit: "توليد الصياغات",
      generating: "جارٍ التوليد...",
      needBrand: "أنشئ علامة تجارية أولًا قبل توليد المحتوى.",
      needKey: "اربط مفتاح API للمزود المحدد في الإعدادات أولًا.",
      resultsTitle: "الصياغات المقترحة",
      editorTitle: "المراجعة والتعديل والحفظ",
      saveEdits: "حفظ التعديلات",
      saved: "تم حفظ التعديلات في السجل.",
      copy: "نسخ",
      copied: "تم النسخ!",
      useVariation: "فتح في المحرر",
    },
    history: {
      title: "سجل التوليدات",
      subtitle: "ابحث وراجع وعدّل وأعد توليد منشوراتك السابقة.",
      searchPlaceholder: "ابحث في الوصف أو الكابشن...",
      allBrands: "كل العلامات",
      allStatuses: "كل الحالات",
      empty: "لا توجد نتائج مطابقة للبحث حاليًا.",
      regenerate: "إعادة التوليد",
      remove: "حذف",
      snapshot: "لقطة العلامة وقت التوليد",
      prev: "السابق",
      next: "التالي",
    },
    admin: {
      title: "تحليلات المنصة",
      subtitle: "إحصائيات مجمّعة فقط للمشرف العام (بدون مفاتيح أو محتوى خاص).",
      totalUsers: "المستخدمون",
      totalBrands: "العلامات",
      activeKeys: "مفاتيح BYOK النشطة",
      totalGenerations: "إجمالي التوليدات",
      successRate: "نسبة النجاح",
      failed: "فاشلة",
      byModel: "حسب النموذج",
      byLanguage: "حسب اللغة",
      forbidden: "يتطلب عرض تحليلات المنصة صلاحية المشرف العام.",
    },
    common: {
      loading: "جارٍ التحميل...",
      error: "حدث خطأ غير متوقع.",
      authRequired: "يرجى تسجيل الدخول للمتابعة.",
    },
  },
  "ar-eg": {
    appName: "بصري AI",
    tagline: "استوديو محتوى إنستغرام على مزاج البراند بتاعك",
    heroTitle: "كابشنات وهاشتاجات إنستغرام على هوية البراند — بمفتاح OpenAI أو Gemini بتاعك.",
    heroSubtitle:
      "اعمل بروفايل لكل براند عندك، وطلّع كذا صياغة بالمصري أو الفصحى أو الإنجليزي، عدّل براحتك قبل النشر وكل حاجة بتتحفظ في السجل.",
    getStarted: "ابدأ دلوقتي",
    signIn: "سجّل دخول",
    signOut: "تسجيل خروج",
    signUp: "اعمل حساب",
    resetPassword: "نسيت الباسورد",
    nav: {
      dashboard: "الرئيسية",
      generate: "اعمل بوست",
      brands: "البراندات",
      history: "السجل",
      settings: "الإعدادات",
      admin: "الأدمن",
    },
    features: {
      brandAwareTitle: "البراند محفوظ دايمًا",
      brandAwareDesc:
        "سجّل جمهورك وأسلوب كلامك واللغة مرة واحدة لكل براند، والنظام هيفتكرها في كل بوست.",
      byokTitle: "مفتاحك في إيدك",
      byokDesc:
        "اربط مفتاح OpenAI (الافتراضي) أو Google Gemini بتاعك. بيتحفظ مشفّر على السيرفر في Vault ومبيظهرش تاني في المتصفح.",
      multilingualTitle: "مصري وفصحى وإنجليزي",
      multilingualDesc: "دعم كامل للـ RTL وكتابة طبيعية باللهجة المصرية والفصحى والإنجليزي.",
    },
    auth: {
      title: "ادخل على بصري AI",
      email: "الإيميل",
      password: "الباسورد",
      displayName: "اسمك",
      submitSignIn: "دخول",
      submitSignUp: "اعمل حساب",
      submitReset: "ابعت لينك تغيير الباسورد",
      checkEmail: "شوف الإيميل بتاعك عشان تكمّل.",
      notConfigured:
        "لسه Supabase Auth متظبطش هنا. ضيف NEXT_PUBLIC_SUPABASE_URL و NEXT_PUBLIC_SUPABASE_ANON_KEY عشان تسجّل دخول.",
      needAccount: "معندكش حساب؟ اعمل واحد",
      haveAccount: "عندك حساب؟ ادخل",
      forgotPassword: "نسيت الباسورد؟",
      backToSignIn: "ارجع لتسجيل الدخول",
    },
    dashboard: {
      welcome: "أهلًا بيك تاني",
      subtitle: "نظرة سريعة على شغلك في إنستغرام.",
      checklistTitle: "ابدأ في ٣ خطوات",
      stepKey: "اربط مفتاح OpenAI أو Gemini",
      stepKeyDesc: "هنتأكد منه ونحفظه بأمان في Vault.",
      stepBrand: "اعمل أول براند",
      stepBrandDesc: "حدد الجمهور والـ tone واللغة.",
      stepGenerate: "طلّع أول بوست",
      stepGenerateDesc: "اختار من الصياغات وعدّل واحفظ.",
      done: "خلصت",
      todo: "لسه",
      brandsCount: "البراندات",
      generationsCount: "البوستات المحفوظة",
      apiKeyStatus: "مفاتيح الـ AI",
      configured: "مربوط",
      missing: "مش مربوط",
    },
    settings: {
      title: "الإعدادات",
      profileTitle: "حسابك",
      displayName: "الاسم",
      preferredLanguage: "لغة الواجهة",
      saveProfile: "احفظ",
      profileSaved: "تم حفظ البيانات.",
      byokTitle: "مفاتيح OpenAI و Gemini (BYOK)",
      byokDesc:
        "المفتاح بيتأكد منه على السيرفر وبيتحفظ في Supabase Vault ومحدش بيشوفه تاني. اشتراكات ChatGPT Go وGemini Pro العادية مفيهاش مفتاح API — استخدم مفتاح OpenAI أو Gemini API.",
      keyInputLabel: "حط مفتاح API جديد",
      keyPlaceholder: "sk-... أو AIza...",
      validateAndSave: "اتأكد واحفظ",
      revokeKey: "امسح المفتاح",
      keySaved: "المفتاح شغال واتحفظ تمام.",
      keyRevoked: "تم مسح المفتاح.",
      keyStatusValid: "في مفتاح شغال آخره",
      keyStatusMissing: "مفيش مفتاح مربوط دلوقتي.",
    },
    brands: {
      title: "البراندات",
      subtitle: "احفظ تفاصيل كل براند عشان البوستات تطلع على نفس الستايل.",
      newBrand: "براند جديد",
      editBrand: "عدّل البراند",
      name: "اسم البراند",
      description: "نبذة عنه",
      audience: "الجمهور",
      tone: "أسلوب الكلام (Tone)",
      language: "لغة البوستات الأساسية",
      guidance: "تعليمات للكتابة",
      visualNotes: "ملاحظات الستايل البصري (اختياري)",
      save: "احفظ البراند",
      cancel: "إلغاء",
      edit: "تعديل",
      remove: "حذف",
      empty: "مفيش براندات لسه. اعمل أول براند عشان تبدأ.",
    },
    generate: {
      title: "استوديو إنستغرام",
      subtitle: "طلّع كابشنات وهاشتاجات على ستايل البراند بتاعك.",
      brand: "البراند",
      language: "لغة البوست",
      tone: "غيّر الـ Tone (اختياري)",
      model: "الموديل",
      variations: "عدد الصياغات",
      brief: "عايز البوست يتكلم عن إيه؟",
      briefPlaceholder: "اكتب العرض أو الخبر أو الفكرة...",
      constraints: "شروط إضافية (اختياري)",
      constraintsPlaceholder: "بلاش إيموجي، يبقى قصير، فيه CTA معين...",
      submit: "طلّع الصياغات",
      generating: "بنكتبلك دلوقتي...",
      needBrand: "اعمل براند الأول قبل ما تولّد بوست.",
      needKey: "اربط مفتاح API للمزود اللي اخترته في الإعدادات الأول.",
      resultsTitle: "الاقتراحات",
      editorTitle: "عدّل واحفظ النسخة النهائية",
      saveEdits: "احفظ التعديل",
      saved: "اتحفظ في السجل تمام.",
      copy: "نسخ",
      copied: "اتنسخ!",
      useVariation: "عدّل دي",
    },
    history: {
      title: "السجل",
      subtitle: "دوّر وعدّل أو عيد توليد البوستات القديمة.",
      searchPlaceholder: "دوّر في البوستات...",
      allBrands: "كل البراندات",
      allStatuses: "كل الحالات",
      empty: "مفيش بوستات مطابقة للبحث.",
      regenerate: "عيد التوليد",
      remove: "حذف",
      snapshot: "تفاصيل البراند وقتها",
      prev: "اللي فات",
      next: "اللي بعده",
    },
    admin: {
      title: "إحصائيات المنصة",
      subtitle: "أرقام مجمّعة بس للسوبر أدمن (مفيش مفاتيح ولا محتوى خاص).",
      totalUsers: "المستخدمين",
      totalBrands: "البراندات",
      activeKeys: "مفاتيح شغالة",
      totalGenerations: "كل التوليدات",
      successRate: "نسبة النجاح",
      failed: "فشل",
      byModel: "بالموديل",
      byLanguage: "باللغة",
      forbidden: "الصفحة دي للسوبر أدمن بس.",
    },
    common: {
      loading: "ثواني...",
      error: "حصل مشكلة، جرّب تاني.",
      authRequired: "سجّل دخول الأول عشان تكمّل.",
    },
  },
};

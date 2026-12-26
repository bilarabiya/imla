<div align="center" dir="rtl">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/header-dark.png">
  <img alt="إملاء" width="420" src="images/header-light.png">
</picture>

### قاموس حُرّ يدقق الإملاء العربي في برامجك

<p align="center" dir="rtl">
<a href="https://github.com/bilarabiya/imla/releases/latest"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/imla/version-dark.svg"><img alt="الإصدار" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/imla/version-light.svg"></picture></a>
<a href="https://github.com/bilarabiya/imla/actions/workflows/test.yml"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/imla/tests-dark.svg"><img alt="الاختبارات" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/imla/tests-light.svg"></picture></a>
<a href="https://github.com/bilarabiya/imla/blob/main/COPYING"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/imla/license-dark.svg"><img alt="الرخصة" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/imla/license-light.svg"></picture></a>
<a href="https://bilarabiya.github.io/projects/imla/"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/imla/page-dark.svg"><img alt="الشرح في الموقع" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/imla/page-light.svg"></picture></a>
</p>

</div>

<div dir="rtl">

في البرامج الحرة مدقق إملائي عربي منذ سنوات، وهو قاموس [آية سبل](https://github.com/linuxscout/ayaspell). يعرف العربية جيدا، لكنه كثيرا ما يقترح كلمات لا وجود لها، ويقبل أخطاء شائعة مثل «شيئ». أخذناه وأصلحنا اقتراحاته، وأضفنا إليه ما ينقصه. لا شيء جديد تتعلمه: الخط الأحمر نفسه في برنامجك نفسه، لكنه يصيب أكثر.

</div>

<p align="center"><img alt="تصحيح أربعة أخطاء من قائمة الزر الأيمن في لايبر أوفيس" src="images/demo.gif"></p>

<div dir="rtl">

## ما الذي تغير

1. **الاقتراح الأول أصدق**: تكتب «المدرسه» فتجد «المدرسة» أولا. في أخطاء حقيقية أبقيناها جانبا ولم نَبنِ عليها، جاءت الكلمة الصحيحة أولا في 72% مما اكتشفه، وكانت 60%.
2. **أخطاء كان يقبلها**: مثل «شيئ» و«انجليزي» و«اكثر» و«أستخدام».
3. **كلمات كان يجهلها**: نحو 2800 كلمة واسم، مثل «عصائر» و«هشة» و«إنزيمات» و«السلاجقة».
4. **أفعال كان يرفضها**: مثل «كتبوه» و«يعرفونه» و«استخدموها»، لأن ملفه تنقصه قواعد الضمائر بعد واو الجماعة. أضفناها، فقبل نحو 5900 صورة شائعة.
5. **الكلمة كما خُزّنت**: الحروف الخفية، والأشكال القديمة، والهمزة المخزنة وحدها لا تجعل الكلمة الصحيحة خطأ.
6. **إزعاج أقل**: في أربعين مقالة مختارة من ويكيبيديا، كان الخط الأحمر تحت 3.2% من الكلمات، وصار تحت 2.0%، ومعظم ما بقي أسماء نادرة.

## التثبيت

الملفات في صفحة [الإصدارات](https://github.com/bilarabiya/imla/releases/latest).

**لايبر أوفيس**: نزّل الملف المنتهي بـ <code dir="ltr">.oxt</code> وافتحه، ثم أعد تشغيل البرنامج. واجعل لغة المستند العربية.

**ثندربيرد**: نزّل الملف المنتهي بـ <code dir="ltr">.xpi</code>، وثبّته من صفحة الإضافات.

**فيرفكس وكيت وبرامج أخرى على لينكس**: نزّل الملف المنتهي بـ <code dir="ltr">.zip</code> وفُكّه، ثم:

</div>

```sh
sudo cp ar.aff ar.dic /usr/share/hunspell/
```

<div dir="rtl">

إن كان في نظامك قاموس عربي من قبل فسيحل هذا محله، وقد يعيده تحديث النظام.

**فيم ونيوفيم**: ضع الملف `ar.utf-8.spl` في <code dir="ltr">&#126;/.vim/spell</code> أو <code dir="ltr">&#126;/.config/nvim/spell</code>، وأضف إلى إعداداتك:

</div>

```vim
set spell spelllang=ar
set termbidi
```

<div dir="rtl">

السطر الثاني للطرفية التي تصل الحروف العربية وترتبها بنفسها. وإن كانت طرفيتك لا تفعل فاكتب `set noarabicshape` وقت التصحيح، فمن دون أحدهما لا يقترح فيم «الإنسان» لمن كتب «الانسان».

## أين جربناه

لايبر أوفيس وثندربيرد وفيرفكس وكيت وفيم ونيوفيم، ومكتبات الإملاء التي تستعملها برامج جنوم وكدي. ولم نجربه في كروميوم.

## حدود معروفة

1. يفحص كل كلمة وحدها، فلا يعرف أن «ان» في موضعها «إن» أو «أن»، ولا يكتشف كلمة صحيحة في غير مكانها. لذلك يفوته أكثر من ربع الأخطاء.
2. يضع الخط الأحمر تحت الأسماء النادرة.
3. في فيم يضع الخط الأحمر تحت الكلمات المشكولة.

## ساعدنا

وجدت كلمة صحيحة تحتها خط أحمر، أو خطأ يقبله؟ [أخبرنا به](https://github.com/bilarabiya/imla/issues). الكلمات في ملفات صغيرة تُقرأ وتُعدَّل: `words/added.tsv` لما أضفناه، و`words/wrong.tsv` لما نرفضه مع سببه.

## للمطورين

تحتاج إلى بايثون و hunspell:

</div>

```sh
python3 build.py
python3 pack.py
python3 measure.py build/dictionary/ar
python3 -m unittest discover -s tests
```

<div dir="rtl">

يقيس `measure.py` أي قاموس عربي بهذه الصيغة، فقس به قاموسك أيضا. ويصنع `vim.py` ملف فيم. والتصميم والأرقام كاملة في `docs/design.md`. والقواعد التي نتبعها، وحالات يُختبر بها أي مدقق نفسه، في [مرجع الإملاء](https://bilarabiya.github.io/reference/spell/).

## شكر

إلى محمد كبداني وطه زروقي صاحبي آية سبل، وإلى أحمد عبد الرحمن ساتي وكريم بوزوبع وسي لحسن أوراغ الذين جمعوا [الأخطاء الحقيقية](http://hdl.handle.net/11372/LRT-4763)، وإلى محرري ويكيبيديا العربية.

</div>

<br>

<div align="center" dir="rtl">

جزء من [بالعربية](https://github.com/bilarabiya) · رخصة GPL 2 أو LGPL 2.1 أو MPL 1.1، ومجموعات الأخطاء برخصة CC BY-SA 4.0

</div>

from pydoc import describe
from pydantic import BaseModel,Field
from typing import List, Optional

class Medicalterminology(BaseModel):
    describe: str = Field(description='描述')
    cn_name:str = Field(description='中文名称')
    en_name:str = Field(description='英文名称')
    label:str = Field(description='标签',default='Medicalterminology')

class Animal(BaseModel):
    describe: str = Field(description='描述')
    cn_name:str = Field(description='中文名称')
    kingdom:str = Field(description='界')
    phylum:str = Field(description='门')
    subphylum:str = Field(description='亚门')
    class_name:str = Field(description='纲')
    subclass:str = Field(description='亚纲')
    order:str = Field(description='目')
    label:str = Field(description='标签',default='Animal')

class Word(BaseModel):
    describe: str = Field(description='描述')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    label: str = Field(description='标签',default='Word')
    source:str = Field(description='来源')
    pinyin:str = Field(description='拼音')
    synonym:str = Field(description='近义词')
    antonym:str = Field(description='反义词')
    explanation: str = Field(description='释义')

class Amusement(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Amusement')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class sport(BaseModel):#1
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='sport')
    cn_name: str = Field(description='中文名称')
    symbol: str = Field(description='象征')
    content: str = Field(description='内容')
    reflect: str = Field(description='体现')

class ReligiousFigures(BaseModel):#1
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='ReligiousFigures')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    source: str = Field(description='来源')
    explanation: str = Field(description='释义')
    nature: str = Field(description='性质')

class ChineseBrand(BaseModel):#1
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='ChineseBrand')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Politics(BaseModel):#1
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Politics')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Technology(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Technology')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    characteristics: str = Field(description='特点')

class Medical(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Medical')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    pinyin: str = Field(description='拼音')
    nickname: str = Field(description='别称')

class ChineseLiterature(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='ChineseLiterature')
    author: str = Field(description='作者')

class Technologyproducts(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Technologyproducts')
    en_name: str = Field(description='英文名称')

class Terrain(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Terrain')
    cn_name: str = Field(description='中文名称')
    geographical: str = Field(description='地理位置')
    opening: str = Field(description='开放时间')
    ticket: str = Field(description='门票价格')
    attractions: str = Field(description='著名景点')
    recommendedduration: str = Field(description='建议游玩时长')
    season: str = Field(description='适宜游玩季节')

class Entertainmentterminology(BaseModel):#1
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Entertainmentterminology')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Communication(BaseModel):#1
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Communication')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Internet(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Internet')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    classification: str = Field(description='分类')

class Animation(BaseModel):#1
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Animation')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    classification: str = Field(description='分类')
    abbreviation: str = Field(description='简称')
    issuancemethod: str = Field(description='发行方式')

class Character(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Character')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    ethnicity: str = Field(description='民族')
    dateofBirth: str = Field(description='出生日期')
    alias: str = Field(description='别名')
    nationality: str = Field(description='国籍')
    placeofBirth: str = Field(description='出生地')
    occupation: str = Field(description='职业')
    majorAchievements: str = Field(description='主要成就')
    worksFeatured: str = Field(description='登场作品')
    gender: str = Field(description='性别')
   
class Culture(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Culture')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    pinyin: str = Field(description='拼音')
    abbreviation: str = Field(description='简称')
    attribute: str = Field(description='属性')

class Location(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Location')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Books(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Books')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    concept: str = Field(description='概念')

class discipline(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='discipline')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Nature(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Nature')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Architecture(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Architecture')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Education(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Education')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Buddhism(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Buddhism')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class acrobatics(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='acrobatics')
    cn_name: str = Field(description='中文名称')

class Economy(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Economy')
    cn_name: str = Field(description='中文名称')

class History(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='History')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    pinyin: str = Field(description='拼音')

class Propernoun(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Propernoun')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Sports(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Sports')
    cn_name: str = Field(description='中文名称')

class Novel(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Novel')
    cn_name: str = Field(description='中文名称')

class Company(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Company')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Publication(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Publication')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    type: str = Field(description='类型')

class Single(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Single')
    cn_name: str = Field(description='中文名称')
    blongs: str = Field(description='所属专辑')
    duration: str = Field(description='歌曲时长')
    releasedate: str = Field(description='发行时间')
    originalSinger: str = Field(description='歌曲原唱')
    lyricist: str = Field(description='填词')
    composer: str = Field(description='谱曲')
    language: str = Field(description='歌曲语言')
 
class Sportsitems(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Sportsitems')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Society(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Society')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    attribute: str = Field(description='属性')
    original_name: str = Field(description='原版名称')
    status: str = Field(description='现状')
    abbreviation: str = Field(description='简称')
    purpose: str = Field(description='作用')

class Literature(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Literature')
    cn_name: str = Field(description='中文名称')

class Legalterminology(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Legalterminology')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Specialtyproducts(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Specialtyproducts')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Software(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Software')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Economicfigures(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Economicfigures')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Internetproducts(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Internetproducts')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Sportsevents(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Sports events')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Science(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Science')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    nickname: str = Field(description='别称')
    department_of_Consultation: str = Field(description='就诊科室')
    common_Causes: str = Field(description='常见病因')
    common_Symptoms: str = Field(description='常见症状')
    category: str = Field(description='类别')
    frequently_Affected_Groups: str = Field(description='多发群体') 
    attributes: str = Field(description='属性')
    infectiousness: str = Field(description='传染性')
    applications: str = Field(description='应用')
    foreign_Language_Abbreviations: str = Field(description='外语缩写')
    expressions: str = Field(description='表达式')
    applied_Disciplines: str = Field(description='应用学科')
    applicable_Field_Range: str = Field(description='适用领域范围')
    type: str = Field(description='类型')
    function: str = Field(description='功能')
    purpose: str = Field(description='作用')
    classification: str = Field(description='分类')
    chemical_Formula: str = Field(description='化学式')
    molecular_Weight: str = Field(description='分子量')
    CAS_Registration_Number: str = Field(description='CAS登录号')
    melting_Point: str = Field(description='熔点')
    solubility_in_Water: str = Field(description='水溶性')
    density: str = Field(description='密度')
    appearance: str = Field(description='外观')
    also_Known_As: str = Field(description='又称')

class Religion(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Religion')
    cn_name: str = Field(description='中文名称')

class SocialEvent(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='SocialEvent')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Mountain(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Mountain')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Governmentagency(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Governmentagency')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Geography(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Geography')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Entertainmentworks(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Entertainmentworks')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    type: str = Field(description='类型')
    release_Date: str = Field(description='出品时间')
    production_Company: str = Field(description='出品公司')
    distribution_Company: str = Field(description='发行公司')
    production_Region: str = Field(description='制片区域')
    director: str = Field(description='导演')
    screenwriter: str = Field(description='编剧')
    starring: str = Field(description='主演')
    release_Time: str = Field(description='上映时间')

class Live(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Live')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    contains_Preservatives: str = Field(description='是否包含防腐剂')
    main_Edible_Effects: str = Field(description='主要食用功效')
    suitable_Population: str = Field(description='适用人群')
    inventor: str = Field(description='发明者')

class Language(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Language')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')
    classification: str = Field(description='分类')

class Game(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Game')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

class Officialdocument(BaseModel):
    describe: str = Field(description='描述')
    label: str = Field(description='标签',default='Officialdocument')
    cn_name: str = Field(description='中文名称')
    en_name: str = Field(description='英文名称')

Schemas = {
    "医学术语": Medicalterminology,
    "动物": Animal,
    "字词": Word,
    "娱乐": Amusement,
    "体育": sport,
    "宗教人物": ReligiousFigures,
    "中国品牌": ChineseBrand,
    "政治": Politics,
    "技术": Technology,
    "医学": Medical,
    "中国文学": ChineseLiterature,
    "科技产品": Technologyproducts,
    "地形地貌": Terrain,
    "娱乐术语": Entertainmentterminology,
    "通信技术": Communication,
    "互联网": Internet,
    "动画": Animation,
    "人物": Character,
    "文化": Culture,
    "地点": Location,
    "书籍": Books,
    "学科": discipline,
    "自然": Nature,
    "建筑": Architecture,
    "教育": Education,
    "佛教": Buddhism,
    "曲艺": acrobatics,
    "经济": Economy,
    "历史": History,
    "专有名词": Propernoun,
    "体育项目": Sports,
    "小说": Novel,
    "公司": Company,
    "出版物": Publication,
    "单曲": Single,
    "体育用品": Sportsitems,
    "社会": Society,
    "文学": Literature,
    "法律术语": Legalterminology,
    "特产": Specialtyproducts,
    "软件": Software,
    "经济人物": Economicfigures,
    "互联网产品": Internetproducts,
    "体育赛事": Sportsevents,
    "科学": Science,
    "宗教": Religion,
    "社会事件": SocialEvent,
    "山脉": Mountain,
    "政府机构": Governmentagency,
    "地理": Geography,
    "娱乐作品": Entertainmentworks,
    "生活": Live,
    "语言": Language,
    "游戏": Game,
    "公文": Officialdocument
}


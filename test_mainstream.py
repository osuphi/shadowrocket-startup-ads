"""Broad mainstream coverage, mixed-interface protection and real jq response checks."""
import json
import copy
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest
from urllib.parse import urlsplit

import sync_module as sync
from test_focus_apps import selected_fixture_rows

ROOT = Path(__file__).parent
POLICY = json.loads((ROOT/'reviewed_rules.json').read_text(encoding='utf-8'))


class MainstreamTests(unittest.TestCase):
    def hit(self, rows, url):
        for row in rows:
            if row['section']=='Rule':
                if urlsplit(url).hostname == row['pattern']:
                    return row
            elif re.search(row['pattern'], url):
                return row
        return None

    def test_all_mainstream_positive_and_business_protection_fixtures(self):
        rows = selected_fixture_rows()
        for case in POLICY['regression_cases']:
            with self.subTest(url=case['url']):
                found = self.hit(rows,case['url'])
                self.assertEqual(found['section'] if found else None,case['expected_section'])

    def test_endpoint_names_do_not_match_longer_siblings(self):
        # Synthetic requests for each reviewed path or parameter tightened in this revision.
        rows = selected_fixture_rows()
        for section, examples in (
            ('URL Rewrite', [
                'https://baichuan.baidu.com/rs/adpmobile/launch',
                'https://app.hbooker.com/setting/get_startpage_url_list',
                'https://e.dangdang.com/media/api.php?action=getDeviceStartPage',
                'https://e.dangdang.com/reader/getDeviceStartPage',
                'https://mapi.dianping.com/mapi/operating/loadsplashconfig',
                'https://app.dewu.com/api/v1/app/advertisement',
                'https://imagepc.ctaiot.com/dlabel/0/startpage',
                'https://dudian-oss.oss-cn-shenzhen.aliyuncs.com/dlabel/1/startpage',
                'https://zone.guiderank-app.com/guiderank-web/app/ad/listLaunchADByCity.do',
                'https://amap-aos-info-nogw.amap.com/ws/aos/alimama/splash_screen_rt',
                'https://m.ibuscloud.com/v1/app/getStartPage',
                'https://richmanrules.ksedt.com/intellectWaterfall/find',
                'https://kad.gotokeep.com/op-engine-webapp/v1/ad',
                'https://helper.2bulu.com/getSplash',
                'https://api.internetofcity.cn/api/resource/anon/popups/getSplashList',
                'https://mangaapi.manhuaren.com/v1/public/getStartPageAds',
                'https://api.pinduoduo.com/api/cappuccino/splash',
                'https://appapi.51job.com/api/market/get_launch',
                'https://mage.if.qidian.com/argus/api/v1/client/getsplashscreen',
                'https://client.qunar.com/pitcher-proxy?qrt=p_splashAd',
                'https://editor.sm.cn/launch_picture',
                'https://sh-gateway.shihuo.cn/v1/services/sh-adapi/home/screen',
                'https://r.inews.qq.com/getSplash',
                'https://qt.qq.com/lua/mengyou/get_splash_screen_info',
                'https://api.wmpvp.com/api/v1/config/promote',
                'https://lchttpapi.xczim.com/1.1/functions/getLaunchImageForIOS',
                'https://api.yikaobang.com.cn/index.php/Client/main/startPage',
                'https://api.17kjs.com/meta/ads_targets',
                'https://zua.zhidiantianxia.cn/api/adverts',
            ]),
            ('Map Local', [
                'https://manager.aiqiangua.com:8080/AqgNews/api/start_ad.do',
                'https://mapi.txcmapp.com/api/open/atx2/ad.php',
                'https://mime.baidu.com/v5/start_screen_ads/list',
                'https://www.banyuetanapp.com/byt-api/ad/getAdvertList?adSpaceId=100000002',
                'https://lens.leoao.com/lens/conduct/app/rpc/v2/com.lefit.dubbo.cms.api.front.AppAdvertisingFrontService/getAppAdvertisingNew',
                'https://delivery-api.imdada.cn/v2_0/dada/promote/imax?privacyParam',
                'https://se-api.djiits.com/api/components/launch_ad.json?abbrv_url=1&country=cn&language=zh-CN',
                'https://l0.51fanli.net/app/images/splash/2026/01/asset.jpg',
                'https://api.fengshows.com/api/launchAD',
                'https://gsp.gacmotor.com/gateway/webapi/baseinfo/advertise/getAdvertiseByPositionCode?positionCode=1',
                'https://gugongmini.dpm.org.cn/gugong_applet/open-screen',
                'https://www.haixue.com/advert/app/adInfo/v1/queryAdByPositionCode',
                'https://www.gcores.com/gapi/v1/app-start-pages?page',
                'https://router-app-api.jdcloud.com/v1/board/routerAppSplash',
                'https://www.oschina.net/action/apiv2/get_launcher',
                'https://bp-api.bestv.com.cn/cms/api/free/open/advertisingV2',
                'https://tbgapplet.carlsberg.asia/tuborg/banner/loading',
                'https://abcapi.lenovoimage.com/v1/promote/startup',
                'https://ad.lofter.com/v1.1/yitou/madr',
                'https://mada-travel.17u.cn/mdapi/config/ads',
                'https://api.mcd.cn/bff/portal/home/splash',
                'https://gateway.benewtech.cn/resources-app/app/startup/prepage',
                'https://v3.wufazhuce.com:8000/api/adpreloadlist',
                'https://homefront.qunar.com/front/splash/ad',
                'https://oneapph5.dongfeng-nissan.com.cn/mb-gw/vmsp-discover/rest/business-service/v1/advert/advertinfo',
                'https://app.meruki.cn/?n=Sig.Front.AppFront.GetOpenAdDoorzo',
                'https://www.ymm56.com/short-distance-match-app/openAppAd',
                'https://api.bwton.com/bas/ad',
                'https://mrobot.pconline.com.cn/s-900/onlineinfo/cms/launch',
                'https://acs.m.taobao.com/gw/mtop.etao.noah.query/1.0/tao_splash',
                'https://thor.weidian.com/ares/home.splash',
                'https://client-api-v2.oray.com/materials/SLCC_IOS_STARTUP',
                'https://acs.m.goofish.com/gw/mtop.taobao.idlecommerce.splash.ads',
                'https://shcss.suning.com/shcss-web/api/appImage/queryAppImage.do',
                'https://api-miprint.hannto.com/v1/c/res/app/ad/?app_version',
                'https://mall.meituan.com/api/c/homepage/splash',
                'https://api.xiaoyuzhoufm.com/v1/flash',
                'https://wcprd.hilton.com.cn/app-middleware/graphql?type=splashAd',
                'https://portal-xunyou.qingcdn.com/api/v1/ios/configs/splash_ad',
                'https://api2.yaduo.com/atourlife/activity/appLaunch',
                'https://api5.youonbike.com/ibike-rest-service/user/fun_IBF_GetAdvert',
                'https://xyst.yuanfudao.com/iphone/splashesV1',
                'https://vapp.tmuyun.com/api/app_start_page/list/new',
                'https://us.l.qq.com/exapp',
                'https://apicloud.zol.com.cn/Article/WapLaunchLogo',
                'https://z.onewo.com/passer/api/ads/v1/8/list',
            ]),
        ):
            for url in examples:
                with self.subTest(url=url):
                    self.assertEqual(self.hit(rows, url)['section'], section)
                    self.assertIsNone(self.hit(rows, url + 'Extra'))

    def test_path_and_parameter_boundaries(self):
        rows = selected_fixture_rows()
        base = 'https://gsp.gacmotor.com/gateway/webapi/baseinfo/advertise/getAdvertiseByPositionCode?positionCode='
        for url in ['https://kad.gotokeep.com/op-engine-webapp/v1/address',
                    'https://api.bwton.com/bas/address', 'https://api.mcd.cn/bff/portal/home/splash_config',
                    'https://e.dangdang.com/book/detail?ref=getDeviceStartPage', base + '10']:
            with self.subTest(url=url):
                self.assertIsNone(self.hit(rows, url))
        for url in ['https://kad.gotokeep.com/op-engine-webapp/v1/ad?ios=1',
                    'https://api.bwton.com/bas/ad', base + '1&lang=zh',
                    'https://e.dangdang.com/media/api.php?action=getDeviceStartPage&v=2']:
            with self.subTest(url=url):
                self.assertIsNotNone(self.hit(rows, url))

    def test_csdn_only_rejects_two_ad_endpoints(self):
        rows = selected_fixture_rows()
        for url in ['https://app-gw.csdn.net/silkroad-api/api/v1/assemble/list/pub/channel/app_open_screen_ad',
                    'https://gw.csdn.net/cms-app/v12/home_page/open_advertisement']:
            self.assertEqual(self.hit(rows, url + '?platform=ios')['action'], '- reject')
            self.assertIsNone(self.hit(rows, url + '_settings'))

    def test_important_new_platforms_have_independent_startup_rules(self):
        rows=selected_fixture_rows()
        cases={
          '京东':'https://api.m.jd.com/client.action?functionId=start&client=apple',
          '小红书':'https://edith.rnote.com/api/sns/v1/system_service/splash_config',
          '优酷':'https://un-acs.youku.com/gw/mtop.youku.play.ups.appinfo.get/1.0/',
          '爱奇艺':'https://t7z.cupid.iqiyi.com/mixer?platform=ios',
          '什么值得买':'https://app-api.smzdm.com/util/loading',
          '12306':'https://ad.12306.cn/ad/ser/getAdList',
          '美团 & 美团外卖':'https://wmapi.meituan.com/api/v7/startpicture?platform=ios',
          '中国联通':'https://m.client.10010.com/uniAdmsInterface/getWelcomeAd',
          '腾讯视频':'https://splashqqlive.gtimg.com/a.jpg',
          '墨迹天气':'https://adlaunch.moji.com/a',
        }
        for app,url in cases.items():
            with self.subTest(app=app):
                self.assertEqual(self.hit(rows,url)['app'],app)

    def test_new_simple_startup_rule_on_prereviewed_app_host_is_automatic(self):
        text='#!name=fixture\n[Map Local]\n# > 夸克\n^https://open-cms-api\\.quark\\.cn/splash_v7 data-type=text data="{}" header="Content-Type:application/json"'
        # Registry membership is reviewed beforehand, never inferred from a URL name.
        self.assertIn('open-cms-api.quark.cn', POLICY['auto_update_hosts']['夸克'])
        rows,_=sync.select_rules(text,POLICY)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['selection'],'bounded-upstream-update')
        self.assertTrue(re.search(rows[0]['pattern'],'https://open-cms-api.quark.cn/splash_v7?platform=ios'))
        self.assertFalse(re.search(rows[0]['pattern'],'https://open-cms-api.quark.cn/splash_v7_settings'))

    def test_unknown_host_or_mixed_config_cannot_enter_through_auto_registry(self):
        for pattern in (r'^https://new-unknown\.quark\.cn/splash_v7', r'^https://open-cms-api\.quark\.cn/splash/config'):
            text='#!name=fixture\n[Map Local]\n# > 夸克\n'+pattern+' data-type=text data="{}" header="Content-Type:application/json"'
            rows,_=sync.select_rules(text,POLICY)
            self.assertEqual(rows,[])

    def test_reviewed_launch_paths_do_not_capture_other_features(self):
        rows = selected_fixture_rows()
        examples = [
            ('AcFun', 'api-new.app.acfun.cn/rest/app/flash/screen/'),
            ('财联社', 'api3.cls.cn/v1/boot/ad'),
            ('米家', 'home.mi.com/cgi-op/api/v1/recommendation/openingBanner'),
            ('途家民宿', 'client.tujia.com/bnbapp-node/app/portal/getStartPictureAdvertising'),
            ('航旅纵横', 'oss.umetrip.com/fs/advert/polite'),
            ('快递100', 'p.kuaidi100.com/mobile/mobileapi.do'),
            ('山姆会员商店', 'api-sams.walmartmobile.cn/api/v1/sams/sams-user/screen_promotion/get'),
            ('粉笔', 'tiku.fenbi.com/activity/app/launcher?platform=ios'),
        ]
        for app, path in examples:
            with self.subTest(app=app):
                self.assertEqual(self.hit(rows, 'https://' + path)['app'], app)
                other = path.split('?')[0].rstrip('/') + 'Settings?ref=splash'
                self.assertIsNone(self.hit(rows, 'https://' + other))
        for path in ['home.mi.com/cgi-op/api/v1/recommendation/myTab',
                     'startup.umetrip.com/gateway/api/umetrip/native',
                     'r.inews.qq.com/getQQNewsRemoteConfig',
                     'api-sams.walmartmobile.cn/api/v1/sams/sams-user/window/getGoUpPlus',
                     'j1.pupuapi.com/client/order_settlement/detail',
                     'app.10099.com.cn/contact-web/api/version/getFlashScreenPage',
                     'api-access.pangolin-sdk-toutiao.com/api/ad/',
                     'api-access.pangolin-sdk-toutiao9.com/api/ad/']:
            self.assertIsNone(self.hit(rows, 'https://' + path), path)

    def test_query_order_and_conflicting_selectors(self):
        rows = selected_fixture_rows()
        for base, param in [('client.qunar.com/pitcher-proxy', 'qrt=p_splashAd'),
                            ('wcprd.hilton.com.cn/app-middleware/graphql', 'type=splashAd'),
                            ('app.meruki.cn/', 'n=Sig.Front.AppFront.GetOpenAdDoorzo')]:
            prefix = 'https://' + base + '?'
            key = param.split('=')[0]
            self.assertIsNotNone(self.hit(rows, prefix + 'lang=zh&' + param + '&v=1'))
            for query in ['ref=' + param, param + 'More', key + '=order&' + param, param + '&' + key + '=order']:
                self.assertIsNone(self.hit(rows, prefix + query), query)

    def test_audit_candidates_do_not_enable_unknown_sources(self):
        source = '[URL Rewrite]\n# > 未审核\n' + '\n'.join(
            r'^https://unknown\.example/' + path + ' - reject'
            for path in ('boot/ad', 'loading_ad', 'openingBanner', 'kaiping', 'getStartPictureAdvertising'))
        rows, _ = sync.select_rules(source, POLICY)
        self.assertEqual(rows, [])
        report, _ = sync.coverage_report(rows, POLICY, source)
        self.assertEqual(len(report['review_candidates']), 5)

    def test_declared_mitm_hosts_must_match_the_rule(self):
        row = next(r for r in selected_fixture_rows() if r['app'] == '京东')
        with self.assertRaisesRegex(ValueError, 'hostname scope'):
            sync.validate_rules([{**row, 'hosts': ['unrelated.example']}], POLICY, require_baseline=False)

    def test_native_host_rules_are_exact_and_do_not_add_mitm(self):
        rows=selected_fixture_rows()
        domains=[r for r in rows if r['section']=='Rule']
        self.assertGreaterEqual(len(domains), 19)
        self.assertCountEqual([r['pattern'] for r in domains], POLICY['dedicated_splash_domain_allowlist'])
        self.assertTrue(all(r['hosts']==[] for r in domains))
        for row in domains:
            self.assertIsNone(self.hit(rows,'https://child.'+row['pattern']+'/normal'))
            self.assertIsNone(self.hit(rows,'https://normal.example/path?host='+row['pattern']))
        module=sync.render_module(rows,'osuphi/shadowrocket-startup-ads','main','fixture')
        self.assertNotIn('[Script]',module)
        self.assertNotIn('DOMAIN-SUFFIX,',module.split('[Rule]')[1].split('[URL Rewrite]')[0])

    def test_coverage_guide_lists_each_app_once_under_its_category(self):
        report, guide = sync.coverage_report(selected_fixture_rows(), POLICY, '')
        self.assertIn('[安装与排查](docs/module.md)', guide)
        for entry in report['apps']:
            category = entry['category']
            self.assertIn(f'[{category}](#{category})', guide)
            section = guide.split(f'## {category}\n', 1)[1].split('\n## ', 1)[0]
            row = f"| {entry['app']} | {entry['state']} | {entry['active_rule_count']} |"
            self.assertEqual(guide.count(row), 1)
            self.assertIn(row, section)

    def test_coverage_catalog_does_not_inflate_app_labels_into_device_results(self):
        report,_=sync.coverage_report(selected_fixture_rows(),POLICY,'')
        apps=report['apps']
        self.assertGreaterEqual(len(apps), 90)
        self.assertEqual(len({v['app'] for v in apps}), len(apps))
        self.assertTrue(all(not v['device_tested'] for v in apps))
        self.assertGreater(next(v for v in apps if v['app']=='淘宝')['active_rule_count'],0)
        self.assertTrue(all('etao' not in r['pattern'] for r in selected_fixture_rows() if r['app']=='淘宝'))
        self.assertGreater(next(v for v in apps if v['app']=='一淘')['active_rule_count'],0)
        self.assertEqual(next(v for v in apps if v['app']=='中国广电')['active_rule_count'],0)

    def test_all_new_body_transforms_preserve_unrelated_response_fields(self):
        jq=shutil.which('jq')
        if not jq:
            if os.environ.get('REQUIRE_JQ')=='1':self.fail('jq is mandatory before publication')
            self.skipTest('cloud executes real jq; jq is unavailable locally')
        cases=[
          ('jd-start',{'code':0,'images':[1],'showTimesDaily':5,'keep':7},{'code':0,'images':[],'showTimesDaily':0,'keep':7}),
          ('xhs-splash',{'code':0,'data':{'ads_groups':[1],'splash':{'ad':1},'loading_img':'ad','app_theme':'normal','store':{'normal':1},'login':1}},{'code':0,'data':{'ads_groups':[],'app_theme':'normal','store':{'normal':1},'login':1}}),
          ('iqiyi-ad',{'errorCode':0,'adSlots':[1],'splashLottieFile':'ad','splashUiConfig':{},'keep':7},{'errorCode':0,'keep':7}),
          ('youku-ad',{'code':0,'data':{'data':{'ad':1,'ykad':2,'watermark':'original','stream':{'video':1},'user':{'status':'unchanged'}}}},{'code':0,'data':{'data':{'watermark':'original','stream':{'video':1},'user':{'status':'unchanged'}}}}),
          ('smzdm-loading',{'code':0,'data':{'splash':1,'theme':'dark'},'message':'ok'},
           {'code':0,'data':{'theme':'dark'},'message':'ok'}),
          ('rail-ad',{'code':'00','materialsList':[{'filePath':'ad'}],'advertParam':{'skipTime':5,'keep':7},'message':'ok'},{'code':'00','materialsList':[],'advertParam':{'skipTime':0,'keep':7},'message':'ok'}),
          ('luckin-ad',{'status':'SUCCESS','data':{'ad':1,'city':2},'trace':'id'},
           {'status':'SUCCESS','data':{'city':2},'trace':'id'}),
        ]
        keep = [{'region_code': 2, 'link': 'order'}, {'region_code': '50'}, {}, None, 2]
        for key, original, changed in [
            ('bestv-launch', {'dt': [1], 'user': 2}, {'dt': [], 'user': 2}),
            ('kuaidi-splash', {'adsplash': [1], 'tracking': [2]}, {'tracking': [2]}),
            ('fenbi-launcher', {'data': [{'startTime': 1, 'endTime': 2}, {'startTime': 1}, 'x']},
                               {'data': [{'startTime': 1}, 'x']}),
            ('lawson-launch', {'data': {'ad': 1}}, {'data': {}}),
            ('pupu-ad', {'data': keep + [{'region_code': i} for i in (30, 50, 90, 320, 100, 770)]},
                        {'data': keep}),
        ]:
            cases.append((key, dict(original, code=0, trace='ok'), dict(changed, code=0, trace='ok')))
            for value in [dict(original, code=503), dict(original, success=False), dict(original, error='retry'),
                          {'code': 200, 'data': 'unknown'}, {}]:
                cases.append((key, value, value))
        for key in ('luckin-ad', 'smzdm-loading'):
            for value in [{'status':'ERROR','code':503,'message':'retry','data':{'ad':1,'splash':2}},
                          {'status':'SUCCESS','code':0,'data':['unknown']}, {'other':True}]:
                cases.append((key,value,value))
        taobao={'ret':['SUCCESS'],'data':{'containers':{'splash_home_base':{'base':{'sections':[{'bizData':{'taobao-splash':{'data':[{'imgUrl':'ad'}],'keep':7},'ordinary-product':{'data':[1,2,3]}}}]}}}}}
        expected=copy.deepcopy(taobao)
        expected['data']['containers']['splash_home_base']['base']['sections'][0]['bizData']['taobao-splash']['data']=[]
        cases.append(('taobao-splash',taobao,expected))
        for key,value,expected in cases:
            for original,wanted in [(value,expected),(None,None),([],[]),('unsupported','unsupported')]:
                with self.subTest(transform=key,input=original):
                    result=subprocess.run([jq,'-c',sync.BODY_TRANSFORMS[key]],input=json.dumps(original),capture_output=True,text=True,check=True)
                    self.assertEqual(json.loads(result.stdout),wanted)


if __name__=='__main__':unittest.main()

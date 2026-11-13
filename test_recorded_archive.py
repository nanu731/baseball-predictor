"""Archive grading follows the evaluator's selected, timely public forecast."""
import unittest
from build_static import recorded_archive


class RecordedArchiveTest(unittest.TestCase):
    def test_missing_excluded_pending_and_paired_forecasts(self):
        forecast = dict(event_id='f', issued_at='2027-04-01T12:00:00Z', model_version='P0')
        game = dict(game_id='1', official_date='2027-04-01', scheduled_start='2027-04-01T19:00:00Z',
                    home_team_id='NYA', away_team_id='BOS', state='completed', outcome_event_id='o',
                    selected={'preseason_prior':dict(event_id='f',home_win_probability=.6,verified_at='2027-04-01T12:05:00Z')},
                    exclusion_reason=None)
        forecast.update({key:game[key] for key in ('game_id','official_date','scheduled_start','home_team_id','away_team_id')})
        forecast.update(home_win_probability=.6,artifact_sha256='a'*64)
        members=[dict(forecast_event_id='f',forecast_type='preseason_prior',verified_at='2027-04-01T12:05:00Z',artifact_sha256='a'*64)]
        report = dict(coverage_scope='selected_observed_dates', evaluated_as_of='2027-04-02T12:00:00Z',games=[game])
        archive = dict(forecasts=[],outcomes=[dict(**{key:game[key] for key in ('game_id','official_date','scheduled_start','home_team_id','away_team_id')},event_id='o',home_score=5,away_score=3,home_win=1)])
        shadow = dict(forecasts=[dict(paired_p0=forecast)])
        self.assertEqual(recorded_archive(report,archive,shadow,members)['games'][0]['score_status'],'correct')
        game['selected']['preseason_prior']['home_win_probability']=.9
        with self.assertRaisesRegex(ValueError,'differs'): recorded_archive(report,archive,shadow,members)
        game['selected']['preseason_prior']['home_win_probability']=.4
        forecast['home_win_probability']=.4
        self.assertEqual(recorded_archive(report,archive,shadow,members)['games'][0]['score_status'],'incorrect')
        game['selected']['preseason_prior']['home_win_probability']=.5
        forecast['home_win_probability']=.5
        self.assertEqual(recorded_archive(report,archive,shadow,members)['games'][0]['reason'],'no_favored_team')
        game['outcome_event_id']=None
        self.assertEqual(recorded_archive(report,archive,shadow,members)['games'][0]['score_status'],'pending')
        game['selected']={}
        self.assertEqual(recorded_archive(report,archive,shadow,members)['games'][0]['score_status'],'unavailable')
        game['exclusion_reason']='suspended_or_resumed'
        self.assertEqual(recorded_archive(report,archive,shadow,members)['games'][0]['score_status'],'excluded')


if __name__ == '__main__':
    unittest.main()

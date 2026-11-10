#import "native-launcher.h"
#import <QuartzCore/QuartzCore.h>
#include <cmath>

namespace {
UIColor *ink() { return [UIColor colorWithRed:.07 green:.06 blue:.09 alpha:1]; }
UIColor *stone() { return [UIColor colorWithRed:.13 green:.11 blue:.15 alpha:1]; }
UIColor *gold() { return [UIColor colorWithRed:.98 green:.76 blue:.41 alpha:1]; }
UIColor *ivory() { return [UIColor colorWithRed:1 green:.96 blue:.88 alpha:1]; }
UIColor *muted() { return [UIColor colorWithRed:.81 green:.76 blue:.74 alpha:1]; }
UIColor *jade() { return [UIColor colorWithRed:.59 green:.84 blue:.71 alpha:1]; }
UIColor *terracotta() { return [UIColor colorWithRed:1 green:.67 blue:.54 alpha:1]; }
UIColor *line() { return [gold() colorWithAlphaComponent:.27]; }

NSString *string(const char *value) {
    return value ? [NSString stringWithUTF8String:value] : nil;
}

UIFont *scaled(CGFloat size, UIFontWeight weight, UIFontTextStyle style) {
    return [[UIFontMetrics metricsForTextStyle:style] scaledFontForFont:
        [UIFont systemFontOfSize:size weight:weight]];
}

UILabel *label(CGFloat size, UIFontWeight weight, UIFontTextStyle style, UIColor *color) {
    UILabel *view = [UILabel new];
    view.font = scaled(size, weight, style);
    view.adjustsFontForContentSizeCategory = YES;
    view.numberOfLines = 0;
    view.textColor = color;
    return view;
}

UILabel *eyebrow(NSString *text, UIColor *color) {
    UILabel *view = label(11, UIFontWeightBold, UIFontTextStyleCaption2, color);
    view.font = [UIFont systemFontOfSize:11 weight:UIFontWeightBold];
    view.adjustsFontForContentSizeCategory = NO;
    view.attributedText = [[NSAttributedString alloc] initWithString:text
        attributes:@{NSKernAttributeName:@1.8}];
    return view;
}

UIStackView *stack(NSArray<UIView *> *views, UILayoutConstraintAxis axis, CGFloat space) {
    UIStackView *view = [[UIStackView alloc] initWithArrangedSubviews:views];
    view.axis = axis;
    view.spacing = space;
    return view;
}

UIView *rule() {
    UIView *view = [UIView new];
    view.backgroundColor = line();
    [view.heightAnchor constraintEqualToConstant:1].active = YES;
    return view;
}

UIButton *control(NSString *title, NSString *symbol, NSString *identifier, bool primary,
                  void (^run)(void)) {
    UIButtonConfiguration *cfg = [UIButtonConfiguration plainButtonConfiguration];
    cfg.title = title;
    cfg.titleAlignment = UIButtonConfigurationTitleAlignmentCenter;
    cfg.titleLineBreakMode = NSLineBreakByWordWrapping;
    cfg.image = [UIImage systemImageNamed:symbol];
    cfg.preferredSymbolConfigurationForImage = [UIImageSymbolConfiguration
        configurationWithPointSize:16 weight:UIImageSymbolWeightSemibold];
    cfg.imagePadding = 9;
    cfg.contentInsets = NSDirectionalEdgeInsetsMake(12, 14, 12, 14);
    cfg.baseForegroundColor = primary ? ink() : ivory();
    cfg.titleTextAttributesTransformer = ^NSDictionary *(NSDictionary *incoming) {
        NSMutableDictionary *attributes = [incoming mutableCopy];
        attributes[NSFontAttributeName] = scaled(16, UIFontWeightSemibold, UIFontTextStyleBody);
        return attributes;
    };
    UIBackgroundConfiguration *bg = [UIBackgroundConfiguration clearConfiguration];
    bg.cornerRadius = 12;
    bg.backgroundColor = primary ? gold() : [UIColor.whiteColor colorWithAlphaComponent:.04];
    bg.strokeColor = primary ? gold() : line();
    bg.strokeWidth = 1;
    cfg.background = bg;
    UIButton *button = [UIButton buttonWithConfiguration:cfg
        primaryAction:[UIAction actionWithHandler:^(__kindof UIAction *) { run(); }]];
    button.accessibilityIdentifier = identifier;
    [button.heightAnchor constraintGreaterThanOrEqualToConstant:49].active = YES;
    return button;
}
} // namespace

@implementation MonteLauncherView {
    void (^_send)(MonteMenuAction);
    UIImageView *_art;
    CAGradientLayer *_shade;
    UIScrollView *_scroll;
    UILabel *_headerName;
    UILabel *_headerEdition;
    UIView *_field;
    UIStackView *_composition;
    UIStackView *_brand;
    UILabel *_wordmark;
    UILabel *_tagline;
    UIView *_brandSpace;
    NSLayoutConstraint *_brandSpaceHeight;
    UIView *_card;
    UIStackView *_cardBody;
    UIStackView *_cardHead;
    UILabel *_chapter;
    UILabel *_title;
    UILabel *_body;
    UILabel *_footnote;
    UILabel *_candidate;
    UILabel *_progressNote;
    UIImageView *_glyph;
    UIView *_medallion;
    UIProgressView *_progress;
    UIStackView *_actions;
    NSLayoutConstraint *_brandWidth;
    UIButton *_primary;
    UIButton *_secondary;
    __weak UIButton *_focusedControl;
    MonteMenuAction _primaryAction;
    MonteMenuAction _secondaryAction;
    MonteLauncherStage _stage;
    NSString *_lastCandidate;
    NSString *_lastDetail;
    bool _hasStage;
    bool _lastCancel;
    bool _lastRetry;
    bool _wide;
    bool _laidOut;
    bool _actionsFirst;
    bool _detectedFirst;
}

- (instancetype)initWithAction:(void (^)(MonteMenuAction))action {
    if (!(self = [super initWithFrame:CGRectZero]))
        return nil;
    _send = [action copy];
    self.backgroundColor = ink();
    self.overrideUserInterfaceStyle = UIUserInterfaceStyleDark;
    self.accessibilityIdentifier = @"montezuma.launcher";

    _art = [[UIImageView alloc] initWithImage:[UIImage imageNamed:@"temple-entrance.jpg"]];
    _art.contentMode = UIViewContentModeScaleAspectFill;
    _art.clipsToBounds = YES;
    _art.isAccessibilityElement = NO;
    [self addSubview:_art];
    _shade = [CAGradientLayer layer];
    _shade.startPoint = CGPointMake(.5, 0);
    _shade.endPoint = CGPointMake(.5, 1);
    [self.layer insertSublayer:_shade above:_art.layer];

    _headerName = eyebrow(@"MONTEZUMA’S RETURN!", gold());
    _headerName.accessibilityLabel = @"Montezuma’s Return!";
    _headerName.accessibilityTraits |= UIAccessibilityTraitHeader;
    _headerEdition = eyebrow(@"THE RETAIL EDITION", muted());
    _headerEdition.isAccessibilityElement = NO;
    UIStackView *header = stack(@[_headerName, _headerEdition], UILayoutConstraintAxisHorizontal, 12);
    header.alignment = UIStackViewAlignmentCenter;
    header.distribution = UIStackViewDistributionEqualSpacing;
    header.translatesAutoresizingMaskIntoConstraints = NO;
    [self addSubview:header];

    UIView *rail = rule();
    rail.translatesAutoresizingMaskIntoConstraints = NO;
    [self addSubview:rail];

    _scroll = [UIScrollView new];
    _scroll.contentInsetAdjustmentBehavior = UIScrollViewContentInsetAdjustmentNever;
    _scroll.alwaysBounceVertical = NO;
    _scroll.translatesAutoresizingMaskIntoConstraints = NO;
    [self addSubview:_scroll];
    _field = [UIView new];
    _field.translatesAutoresizingMaskIntoConstraints = NO;
    [_scroll addSubview:_field];

    UILabel *kicker = eyebrow(@"THE ORIGINAL ADVENTURE", gold());
    kicker.isAccessibilityElement = NO;
    _wordmark = label(52, UIFontWeightHeavy, UIFontTextStyleLargeTitle, ivory());
    NSMutableAttributedString *wordmark = [[NSMutableAttributedString alloc] initWithString:@"Montezuma’s\nReturn!"];
    [wordmark addAttribute:NSForegroundColorAttributeName value:gold()
        range:[wordmark.string rangeOfString:@"Return!"]];
    _wordmark.attributedText = wordmark;
    _wordmark.accessibilityLabel = @"Montezuma’s Return!";
    _wordmark.accessibilityTraits |= UIAccessibilityTraitHeader;
    _wordmark.adjustsFontSizeToFitWidth = YES;
    _wordmark.minimumScaleFactor = .55;
    _wordmark.numberOfLines = 2;
    _tagline = label(15, UIFontWeightRegular, UIFontTextStyleSubheadline, muted());
    _tagline.text = @"Ancient temples. Deadly traps.\nOne very good reason to jump.";
    _brandSpace = [UIView new];
    _brandSpace.hidden = YES;
    _brandSpaceHeight = [_brandSpace.heightAnchor constraintEqualToConstant:140];
    _brandSpaceHeight.priority = UILayoutPriorityRequired - 1;
    _brandSpaceHeight.active = YES;
    _brand = stack(@[kicker, _wordmark, _tagline, _brandSpace], UILayoutConstraintAxisVertical, 10);
    [_brand setCustomSpacing:13 afterView:_wordmark];

    _card = [UIView new];
    _card.backgroundColor = stone();
    _card.layer.cornerRadius = 22;
    _card.layer.cornerCurve = kCACornerCurveContinuous;
    _card.layer.borderColor = line().CGColor;
    _card.layer.borderWidth = 1;

    _glyph = [UIImageView new];
    _glyph.contentMode = UIViewContentModeCenter;
    _glyph.translatesAutoresizingMaskIntoConstraints = NO;
    _glyph.accessibilityElementsHidden = YES;
    _medallion = [UIView new];
    _medallion.layer.cornerRadius = 13;
    [_medallion addSubview:_glyph];

    _chapter = eyebrow(@"", gold());
    _chapter.isAccessibilityElement = NO;
    _title = label(24, UIFontWeightBold, UIFontTextStyleTitle2, ivory());
    _title.accessibilityTraits |= UIAccessibilityTraitHeader;
    _body = label(15, UIFontWeightRegular, UIFontTextStyleSubheadline, muted());
    _footnote = label(12, UIFontWeightMedium, UIFontTextStyleFootnote, muted());
    _candidate = label(14, UIFontWeightSemibold, UIFontTextStyleFootnote, ivory());
    _candidate.accessibilityIdentifier = @"montezuma.discFilename";
    _candidate.lineBreakMode = NSLineBreakByTruncatingMiddle;
    _candidate.numberOfLines = 1;

    _actions = stack(@[], UILayoutConstraintAxisVertical, 8);
    _progress = [[UIProgressView alloc] initWithProgressViewStyle:UIProgressViewStyleDefault];
    _progress.trackTintColor = [UIColor.whiteColor colorWithAlphaComponent:.13];
    _progress.progressTintColor = gold();
    _progress.accessibilityLabel = @"Import progress";
    _progressNote = label(12, UIFontWeightSemibold, UIFontTextStyleFootnote, gold());

    UIStackView *headText = stack(@[_chapter, _title], UILayoutConstraintAxisVertical, 4);
    _cardHead = stack(@[_medallion, headText], UILayoutConstraintAxisHorizontal, 12);
    _cardHead.alignment = UIStackViewAlignmentCenter;
    _cardBody = stack(@[_cardHead, _body, _progress, _progressNote, _candidate, _actions, rule(), _footnote],
                      UILayoutConstraintAxisVertical, 10);
    [_cardBody setCustomSpacing:14 afterView:_body];
    _cardBody.translatesAutoresizingMaskIntoConstraints = NO;
    [_card addSubview:_cardBody];

    _composition = stack(@[_brand, _card], UILayoutConstraintAxisVertical, 24);
    _composition.translatesAutoresizingMaskIntoConstraints = NO;
    [_field addSubview:_composition];

    UILayoutGuide *safe = self.safeAreaLayoutGuide;
    UILayoutGuide *content = _scroll.contentLayoutGuide;
    UILayoutGuide *frame = _scroll.frameLayoutGuide;
    NSLayoutConstraint *fillWidth = [_composition.widthAnchor constraintEqualToAnchor:_field.widthAnchor constant:-40];
    fillWidth.priority = UILayoutPriorityDefaultHigh;
    NSLayoutConstraint *centerY = [_composition.centerYAnchor constraintEqualToAnchor:_field.centerYAnchor];
    centerY.priority = UILayoutPriorityDefaultHigh;
    NSLayoutConstraint *fitHeight = [_field.heightAnchor constraintEqualToAnchor:frame.heightAnchor];
    fitHeight.priority = UILayoutPriorityDefaultLow;

    [NSLayoutConstraint activateConstraints:@[
        [header.leadingAnchor constraintEqualToAnchor:safe.leadingAnchor constant:20],
        [header.trailingAnchor constraintEqualToAnchor:safe.trailingAnchor constant:-68],
        [header.topAnchor constraintEqualToAnchor:safe.topAnchor constant:12],
        [header.heightAnchor constraintEqualToConstant:44],
        [rail.topAnchor constraintEqualToAnchor:header.bottomAnchor constant:4],
        [rail.leadingAnchor constraintEqualToAnchor:safe.leadingAnchor constant:20],
        [rail.trailingAnchor constraintEqualToAnchor:safe.trailingAnchor constant:-20],
        [_scroll.topAnchor constraintEqualToAnchor:rail.bottomAnchor],
        [_scroll.leadingAnchor constraintEqualToAnchor:safe.leadingAnchor],
        [_scroll.trailingAnchor constraintEqualToAnchor:safe.trailingAnchor],
        [_scroll.bottomAnchor constraintEqualToAnchor:safe.bottomAnchor],
        [_field.leadingAnchor constraintEqualToAnchor:content.leadingAnchor],
        [_field.trailingAnchor constraintEqualToAnchor:content.trailingAnchor],
        [_field.topAnchor constraintEqualToAnchor:content.topAnchor],
        [_field.bottomAnchor constraintEqualToAnchor:content.bottomAnchor],
        [_field.widthAnchor constraintEqualToAnchor:frame.widthAnchor],
        [_field.heightAnchor constraintGreaterThanOrEqualToAnchor:frame.heightAnchor], fitHeight,
        [_composition.centerXAnchor constraintEqualToAnchor:_field.centerXAnchor],
        [_composition.leadingAnchor constraintGreaterThanOrEqualToAnchor:_field.leadingAnchor constant:20],
        [_composition.widthAnchor constraintLessThanOrEqualToConstant:900], fillWidth, centerY,
        [_composition.topAnchor constraintGreaterThanOrEqualToAnchor:_field.topAnchor constant:18],
        [_composition.bottomAnchor constraintLessThanOrEqualToAnchor:_field.bottomAnchor constant:-18],
        [_medallion.widthAnchor constraintEqualToConstant:47],
        [_medallion.heightAnchor constraintEqualToConstant:47],
        [_glyph.centerXAnchor constraintEqualToAnchor:_medallion.centerXAnchor],
        [_glyph.centerYAnchor constraintEqualToAnchor:_medallion.centerYAnchor],
        [_cardBody.leadingAnchor constraintEqualToAnchor:_card.leadingAnchor constant:18],
        [_cardBody.trailingAnchor constraintEqualToAnchor:_card.trailingAnchor constant:-18],
        [_cardBody.topAnchor constraintEqualToAnchor:_card.topAnchor constant:17],
        [_cardBody.bottomAnchor constraintEqualToAnchor:_card.bottomAnchor constant:-17]
    ]];
    _brandWidth = [_brand.widthAnchor constraintEqualToAnchor:_composition.widthAnchor multiplier:.41];
    [self registerForTraitChanges:@[UITraitPreferredContentSizeCategory.class]
        withHandler:^(__kindof id<UITraitEnvironment> view, UITraitCollection *) {
            MonteLauncherView *launcher = (MonteLauncherView *)view;
            [launcher setNeedsLayout];
        }];
    return self;
}

- (void)layoutSubviews {
    [super layoutSubviews];
    const CGFloat width = CGRectGetWidth(self.safeAreaLayoutGuide.layoutFrame);
    const CGFloat height = CGRectGetHeight(self.bounds);
    const bool accessibility = UIContentSizeCategoryIsAccessibilityCategory(
        self.traitCollection.preferredContentSizeCategory);
    const bool wide = !accessibility && width >= 640;
    const bool tall = CGRectGetWidth(self.bounds) < height;
    _art.frame = CGRectMake(0, 0, CGRectGetWidth(self.bounds), tall ? height * .62 : height);
    _shade.frame = _art.frame;
    _shade.colors = @[(__bridge id)[ink() colorWithAlphaComponent:.68].CGColor,
        (__bridge id)[ink() colorWithAlphaComponent:tall ? .30 : .34].CGColor,
        (__bridge id)[ink() colorWithAlphaComponent:tall ? .36 : .21].CGColor,
        (__bridge id)[ink() colorWithAlphaComponent:tall ? 1 : .63].CGColor];
    _shade.locations = tall ? @[@0, @.19, @.49, @1] : @[@0, @.15, @.60, @1];
    // On small screens, large text is for the disc task. The compact header
    // preserves the title without putting a second title and tagline above it.
    _brand.hidden = accessibility;
    _headerEdition.hidden = accessibility;
    _headerName.isAccessibilityElement = accessibility;
    const bool discScreen = _hasStage && (_stage == MonteLauncherStage::Missing ||
        _stage == MonteLauncherStage::Ready || _stage == MonteLauncherStage::Damaged);
    const bool actionsFirst = accessibility && discScreen;
    // At large text sizes a wrapped heading can fill a compact phone's
    // first screen. Keep both choices with the name of the ISO they refer to.
    const bool detectedFirst = actionsFirst && !_candidate.hidden && std::fmin(width, height) < 430;
    if (_actionsFirst != actionsFirst || _detectedFirst != detectedFirst) {
        _actionsFirst = actionsFirst;
        _detectedFirst = detectedFirst;
        [_cardBody removeArrangedSubview:_body];
        [_cardBody removeArrangedSubview:_cardHead];
        const NSUInteger headIndex = detectedFirst ? [_cardBody.arrangedSubviews indexOfObject:_actions] + 1 : 0;
        [_cardBody insertArrangedSubview:_cardHead atIndex:headIndex];
        UIView *lastPriority = detectedFirst ? _cardHead : _actions;
        const NSUInteger index = actionsFirst ? [_cardBody.arrangedSubviews indexOfObject:lastPriority] + 1 : 1;
        [_cardBody insertArrangedSubview:_body atIndex:index];
        [_cardBody setCustomSpacing:14 afterView:_body];
    }
    _brandSpaceHeight.constant = std::fmin(164, height * .20);
    _brandSpace.hidden = !wide || height < 530 || accessibility;
    if (!_laidOut || _wide != wide) {
        _laidOut = true;
        _wide = wide;
        _brandWidth.active = NO;
        _composition.axis = wide ? UILayoutConstraintAxisHorizontal : UILayoutConstraintAxisVertical;
        _composition.alignment = wide ? UIStackViewAlignmentCenter : UIStackViewAlignmentFill;
        _composition.spacing = wide ? 30 : 22;
        _brandWidth.active = wide;
        const CGFloat size = wide ? 53 : 50;
        UIFont *face = [UIFont fontWithName:@"Copperplate-Bold" size:size] ?:
            [UIFont boldSystemFontOfSize:size];
        _wordmark.font = [[UIFontMetrics metricsForTextStyle:UIFontTextStyleLargeTitle] scaledFontForFont:face];
    }
}

- (void)addControl:(NSString *)title symbol:(NSString *)symbol id:(NSString *)identifier
             action:(MonteMenuAction)action primary:(bool)primary {
    auto send = _send;
    UIButton *view = control(title, symbol, identifier, primary, ^{ send(action); });
    if (action == MonteMenuAction::ImportDisc)
        view.accessibilityHint = @"Opens Files to choose the original U.S. retail V1.29W disc image.";
    [_actions addArrangedSubview:view];
    if (primary) {
        _primary = view;
        _primaryAction = action;
    } else {
        _secondary = view;
        _secondaryAction = action;
    }
}

- (void)presentState:(const MonteLauncherPresentation &)presentation {
    using Stage = MonteLauncherStage;
    using Action = MonteMenuAction;
    const Stage stage = presentation.stage;
    NSString *candidate = string(presentation.candidate) ?: @"";
    NSString *detail = string(presentation.detail) ?: @"";
    const bool transition = !_hasStage || _stage != stage;
    if (transition || ![_lastCandidate isEqualToString:candidate] ||
        ![_lastDetail isEqualToString:detail] || _lastCancel != presentation.can_cancel ||
        _lastRetry != presentation.can_retry_disc) {
        _hasStage = true;
        _stage = stage;
        _lastCandidate = candidate;
        _lastDetail = detail;
        _lastCancel = presentation.can_cancel;
        _lastRetry = presentation.can_retry_disc;

        for (UIView *view in _actions.arrangedSubviews)
            [view removeFromSuperview];
        _primary = _secondary = nil;
        _primaryAction = _secondaryAction = Action::None;
        _actions.hidden = NO;
        _candidate.hidden = YES;
        _progress.hidden = _progressNote.hidden = YES;
        UIColor *accent = gold();
        NSString *symbol = @"opticaldisc";
        NSString *chapter = @"01  /  GAME DISC";
        NSString *title = @"Bring your game disc";
        NSString *body = @"Select the original Montezuma’s Return! disc image (.iso). The launcher checks it before installing the game.";
        NSString *note = @"Use the U.S. retail disc, version V1.29W. If Recents is empty, tap Browse in Files to find your download.";

        switch (stage) {
        case Stage::Missing:
        case Stage::Damaged:
            if (stage == Stage::Damaged) {
                accent = terracotta();
                symbol = @"exclamationmark.circle";
                title = @"Replace the game disc";
                body = detail.length ? [detail stringByAppendingString:@" Choose the original ISO to repair it."] :
                    @"The imported game data is incomplete or has changed. Choose the original ISO to repair it.";
            }
            if (candidate.length) {
                if (stage == Stage::Missing) {
                    title = @"Disc image found";
                    body = @"An ISO is already in this app’s Files folder. Verify and import it to open the game.";
                }
                note = @"Your ISO stays in Files. Import checks for the U.S. retail disc, version V1.29W.";
                [self addControl:@"Verify & Import ISO" symbol:@"arrow.down.to.line" id:@"montezuma.detectedISO"
                          action:Action::UseDetectedDisc primary:true];
                _candidate.hidden = NO;
                _candidate.text = candidate;
                _candidate.accessibilityLabel = [NSString stringWithFormat:@"Disc image: %@", candidate];
                _primary.accessibilityHint = [NSString stringWithFormat:@"Verifies and imports %@.", candidate];
            }
            [self addControl:candidate.length ? @"Browse for another ISO" : @"Choose ISO in Files"
                       symbol:@"folder" id:@"montezuma.chooseISO"
                       action:Action::ImportDisc primary:!candidate.length];
            break;
        case Stage::Ready:
            accent = jade();
            symbol = @"checkmark.seal.fill";
            chapter = @"02  /  READY TO PLAY";
            title = @"Disc verified";
            body = @"Your original game disc is installed and ready.";
            note = @"U.S. retail edition  ·  V1.29W";
            [self addControl:@"Start Game" symbol:@"play.fill" id:@"montezuma.start"
                      action:Action::StartGame primary:true];
            [self addControl:@"Change Disc" symbol:@"opticaldisc" id:@"montezuma.changeDisc"
                      action:Action::ImportDisc primary:false];
            break;
        case Stage::Importing:
            chapter = @"01  /  GAME DISC";
            symbol = @"arrow.down.to.line";
            title = @"Importing your disc";
            body = detail.length ? detail : @"Checking the disc and installing the original game files.";
            note = @"Keep Montezuma’s Return open until the import finishes.";
            _progressNote.hidden = NO;
            _actions.hidden = !presentation.can_cancel;
            if (presentation.can_cancel)
                [self addControl:@"Cancel Import" symbol:@"xmark" id:@"montezuma.cancelImport"
                          action:Action::CancelImport primary:false];
            break;
        case Stage::Message:
            accent = presentation.can_retry_disc ? terracotta() : ivory();
            symbol = presentation.can_retry_disc ? @"exclamationmark.circle" : @"info.circle";
            chapter = @"GAME DATA";
            title = presentation.can_retry_disc ? @"Couldn’t import this disc" : @"Game data update";
            body = detail.length ? detail : @"Return to the launcher to continue.";
            note = presentation.can_retry_disc ? @"Use the original U.S. retail ISO, version V1.29W." :
                @"You can choose a disc or manage saves from the launcher.";
            if (presentation.can_retry_disc)
                [self addControl:@"Choose Another ISO" symbol:@"folder" id:@"montezuma.retryISO"
                          action:Action::ImportDisc primary:true];
            [self addControl:@"Back to Launcher" symbol:@"arrow.left" id:@"montezuma.dismissLauncherMessage"
                      action:Action::DismissLauncherMessage primary:!presentation.can_retry_disc];
            break;
        }
        _chapter.attributedText = [[NSAttributedString alloc] initWithString:chapter
            attributes:@{NSKernAttributeName:@1.8}];
        _chapter.textColor = accent;
        _title.text = title;
        _body.text = body;
        _footnote.text = note;
        _glyph.image = [UIImage systemImageNamed:symbol withConfiguration:
            [UIImageSymbolConfiguration configurationWithPointSize:23 weight:UIImageSymbolWeightMedium]];
        _glyph.tintColor = accent;
        _medallion.backgroundColor = [accent colorWithAlphaComponent:.12];

        [self setNeedsLayout];
        if (transition) {
            [_scroll setContentOffset:CGPointZero animated:NO];
            if (UIAccessibilityIsVoiceOverRunning())
                UIAccessibilityPostNotification(UIAccessibilityLayoutChangedNotification, _title);
        }
    }
    if (stage == Stage::Importing) {
        const bool determinate = std::isfinite(presentation.progress) && presentation.progress >= 0;
        _progress.hidden = !determinate;
        if (determinate)
            _progress.progress = std::fmin(1, presentation.progress);
        const int percent = determinate ? int(std::fmin(1, presentation.progress) * 100) : 0;
        NSString *note = determinate ? [NSString stringWithFormat:@"%d%% complete", percent] :
            (presentation.can_cancel ? @"Preparing the disc…" : @"Working…");
        if (![_progressNote.text isEqualToString:note])
            _progressNote.text = note;
    }
    const Action focus = presentation.focused;
    UIButton *focusedControl = nil;
    for (UIButton *item in @[_primary ?: (id)NSNull.null, _secondary ?: (id)NSNull.null]) {
        if (![item isKindOfClass:UIButton.class])
            continue;
        const Action target = item == _primary ? _primaryAction : _secondaryAction;
        const bool selected = focus != Action::None && focus == target;
        if (selected)
            focusedControl = item;
        item.layer.borderWidth = selected ? 2 : 0;
        item.layer.cornerRadius = 12;
        item.layer.borderColor = (item == _primary ? ink() : gold()).CGColor;
    }
    if (focusedControl != _focusedControl) {
        _focusedControl = focusedControl;
        if (focusedControl) {
            [self layoutIfNeeded];
            CGRect frame = [_scroll convertRect:focusedControl.bounds fromView:focusedControl];
            [_scroll scrollRectToVisible:CGRectInset(frame, -4, -4) animated:NO];
        }
    }
}
@end
